"""Read saved pipeline runs and aggregate matching and resource metrics."""

import csv
import json
import logging
from math import fsum, isfinite, isclose
from pathlib import Path
from statistics import fmean

from schema_matches import extract_schema


logger = logging.getLogger(__name__)
TARGET_DATASET = Path(__file__).resolve().parent.parent / "dataset/RSchema/preprocessing/results/cleaned.jsonl"
TOKEN_KINDS = ("input", "output", "total")
TIME_KINDS = ("total", "python", "llm")
TOKEN_FIELDS = tuple(f"{kind}_tokens" for kind in TOKEN_KINDS)
RECORD_FIELDS = ("spec_id", "input_line", "status")
EVENT_FIELDS = ("stage", "iteration", "create_queries")
TIMING_FIELDS = ("elapsed_seconds", "llm_seconds", "pipeline_total_seconds")


def read_targets(path):
    targets = {}
    with path.open(encoding="utf-8-sig") as source:
        for line_number, line in enumerate(source, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
                spec_id = row["id"]
                if type(spec_id) not in (int, str) or not str(spec_id).strip():
                    raise ValueError("Expected a nonempty dataset ID.")
                spec_id = str(spec_id)
                if spec_id in targets:
                    raise ValueError(f"Duplicate dataset ID {spec_id!r}.")
                targets[spec_id] = extract_schema(row["ddl_schema"])
            except (KeyError, TypeError, ValueError) as error:
                raise ValueError(f"{path}:{line_number}: {error}") from error
    if not targets:
        raise ValueError(f"No target schemas found in {path}.")
    return targets


def read_rows(path, required, optional=()):
    # Retry prompts can contain the full history and exceed the default CSV limit.
    csv.field_size_limit(max(csv.field_size_limit(), 64 * 1024 * 1024))
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source, strict=True)
        missing = set(required).difference(reader.fieldnames or ())
        if missing:
            raise ValueError(f"{path} is missing CSV fields: {', '.join(sorted(missing))}")
        for row in reader:
            if None in row or None in row.values():
                raise ValueError(f"{path}:{reader.line_num}: CSV row does not match its header.")
            yield {field: row.get(field, "") for field in (*required, *optional)}


def read_number(value, parse):
    if not value.strip():
        return None
    number = parse(value)
    if number < 0 or (parse is float and not isfinite(number)):
        raise ValueError(f"Expected a finite, nonnegative value, got {value!r}.")
    return number


def record_key(row):
    line = read_number(row["input_line"], int)
    if not row["spec_id"].strip() or not line:
        raise ValueError("Expected spec_id and a positive input_line in the pipeline report.")
    return row["spec_id"], line


def token_counts(row, extraction=None):
    counts = {}
    for kind, field in zip(TOKEN_KINDS, TOKEN_FIELDS, strict=True):
        count = read_number(row[field], int)
        counts[kind] = extraction[kind] if extraction is not None and count is None else count
    if counts["total"] is None and counts["input"] is not None and counts["output"] is not None:
        counts["total"] = counts["input"] + counts["output"]
    return counts


def read_extraction_tokens(path):
    if not path.exists():
        return {}
    extractions = {}
    for row in read_rows(path, RECORD_FIELDS, TOKEN_FIELDS):
        key = record_key(row)
        if key in extractions:
            raise ValueError(f"{path}: duplicate extraction for {key}.")
        extractions[key] = token_counts(row)
    return extractions


def known_sum(values):
    return fsum(values) if all(value is not None for value in values) else None


def measure_resources(rows, extraction):
    events = []
    for row in rows:
        stage = row["stage"]
        if stage not in {"input", "extraction", "schema"}:
            raise ValueError(f"Unexpected pipeline stage {stage!r}.")
        events.append({
            "stage": stage,
            "iteration": read_number(row["iteration"], int),
            "status": row["status"],
            "tokens": token_counts(row, extraction if stage == "extraction" else None),
            "elapsed_seconds": read_number(row["elapsed_seconds"], float),
            "llm_seconds": read_number(row["llm_seconds"], float),
        })
    requests = [event for event in events if event["stage"] != "input"]
    tokens = {}
    reporting = {}
    for kind in TOKEN_KINDS:
        values = [event["tokens"][kind] for event in requests if event["tokens"][kind] is not None]
        tokens[kind] = sum(values) if values or not requests else None
        reporting[kind] = len(values)

    # A schema-only CSV can keep totals that include an omitted extraction stage.
    schema_only = all(event["stage"] == "schema" for event in events)
    total = None if schema_only else read_number(rows[-1]["pipeline_total_seconds"], float)
    source = "pipeline_total_seconds" if total is not None else None
    if total is None:
        total = known_sum([event["elapsed_seconds"] for event in events])
        if total is not None:
            source = "sum_elapsed_seconds"
    llm = known_sum([event["llm_seconds"] for event in requests])
    python = None
    if total is not None and llm is not None:
        if llm > total and not isclose(llm, total, abs_tol=1e-6):
            raise ValueError("Summed LLM request time exceeds the total pipeline time.")
        python = max(0.0, total - llm)
    return {
        "tokens": tokens,
        "reported_token_events": reporting,
        "llm_event_count": len(requests),
        "seconds": {"total": total, "python": python, "llm": llm},
        "total_time_source": source,
        "events": events,
    }


def read_run(folder, targets, *, terminal_fields=(), terminal_metrics=None):
    """Read each specification's final schema and resource use across all its events."""
    extractions = read_extraction_tokens(folder / "extraction_results.csv")
    by_record = {}
    for row in read_rows(
        folder / "results.csv", (*RECORD_FIELDS, *EVENT_FIELDS),
        (*TOKEN_FIELDS, *TIMING_FIELDS, *terminal_fields),
    ):
        by_record.setdefault(record_key(row), []).append(row)
    if not by_record:
        raise ValueError(f"{folder}/results.csv contains no pipeline events.")

    records = []
    for (spec_id, input_line), rows in sorted(by_record.items(), key=lambda item: item[0][1]):
        terminal = rows[-1]
        status = terminal["status"]
        try:
            if spec_id not in targets and status != "error":
                raise ValueError("ID was not found in the cleaned dataset.")
            ddl = json.loads(terminal["create_queries"]) if status != "error" and terminal["create_queries"] else None
            if ddl is not None and (not isinstance(ddl, list) or not all(isinstance(query, str) for query in ddl)):
                raise ValueError("Expected create_queries to be a JSON array of SQL statements.")
            generated_schema = {}
            if ddl:
                try:
                    generated_schema = extract_schema(ddl)
                except ValueError as error:
                    if status != "generated":
                        raise
                    logger.warning(
                        "%s, input line %s, ID %r: %s. Scoring this generated schema as zero matches.",
                        folder, input_line, spec_id, error,
                    )
            records.append({
                "spec_id": spec_id,
                "input_line": input_line,
                "status": status,
                **(terminal_metrics(terminal) if terminal_metrics is not None else {}),
                "generated_schema": generated_schema,
                "target_schema": targets.get(spec_id),
                **measure_resources(rows, extractions.get((spec_id, input_line))),
            })
        except ValueError as error:
            raise ValueError(f"{folder.name}, input line {input_line}, ID {spec_id!r}: {error}") from error
    return records


def mean_available(values):
    known = [value for value in values if value is not None]
    return fmean(known) if known else None


def summarize_run(records):
    """Average schema scores, token counts, and timings for one scored run."""
    token_means = {}
    for kind in TOKEN_KINDS:
        values = [record["tokens"][kind] for record in records if record["tokens"][kind] is not None]
        token_means[kind] = sum(values) / len(records) if values else None
    return {
        "record_count": len(records),
        "mean_table_match_pct": {
            method: mean_available(record["tables"][f"{method}_pct"] for record in records)
            for method in ("exact", "similarity")
        },
        "mean_column_match_pct": {
            method: mean_available(record["columns"][f"{method}_pct"] for record in records)
            for method in ("exact", "similarity")
        },
        "mean_tokens": token_means,
        "reported_token_events": {
            kind: sum(record["reported_token_events"][kind] for record in records) for kind in TOKEN_KINDS
        },
        "llm_event_count": sum(record["llm_event_count"] for record in records),
        "mean_seconds": {
            kind: mean_available(record["seconds"][kind] for record in records) for kind in TIME_KINDS
        },
        "timed_record_counts": {
            kind: sum(record["seconds"][kind] is not None for record in records) for kind in TIME_KINDS
        },
    }
