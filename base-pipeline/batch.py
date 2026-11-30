"""Run one direct SQL request per JSONL specification and write a CSV trace."""

from collections.abc import Callable
import csv
from itertools import islice
import json
import logging
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from base_pipeline.run import build_request, load_prompt, response_fields
from pipeline.llm import LLMClient, LLMError, LLMResponse
from util.jsonl_records import (
    _nonblank_records,
    _read_record,
    _select_record_range,
    _select_records_by_word_count,
    validate_record_range,
)


_LOGGER = logging.getLogger("pipeline.base")
_BATCH_RECORD_LIMIT = 1000
CSV_COLUMNS = (
    "spec_id", "input_line", "stage", "iteration", "status", "database_specification",
    "prompt", "model_response", "input_tokens", "output_tokens", "total_tokens",
    "feedback", "create_queries", "elapsed_seconds", "llm_seconds", "pipeline_total_seconds",
)


def _prepare_row(line_number, line, specification_field, id_field, prompt):
    spec_id, specification, error = _read_record(
        line, line_number, specification_field, id_field, logger=_LOGGER,
    )
    identity = {"spec_id": spec_id, "input_line": line_number}
    if error is not None:
        return {**identity, **error}
    return {
        **identity, "stage": "schema", "iteration": 1,
        "database_specification": specification, "prompt": build_request(specification, prompt),
    }


def _standard_rows(records, prepare, complete):
    for index, (line_number, line) in enumerate(records, start=1):
        _LOGGER.info("Processing record %d (input line %d)", index, line_number)
        started_at = monotonic()
        row = prepare(line_number, line)
        if "prompt" in row:
            messages = [message.copy() for message in row["prompt"]]
            request_started_at = monotonic()
            try:
                response = complete(messages)
            except RuntimeError as error:
                response = error
            row["llm_seconds"] = monotonic() - request_started_at
            row.update(response_fields(response))
        row["pipeline_total_seconds"] = row["elapsed_seconds"] = monotonic() - started_at
        yield row


def _provider_rows(records, prepare, complete_batch):
    records = iter(records)
    while group := list(islice(records, _BATCH_RECORD_LIMIT)):
        rows = [(f"line-{line_number}", prepare(line_number, line)) for line_number, line in group]
        requests = {key: [message.copy() for message in row["prompt"]]
                    for key, row in rows if "prompt" in row}
        responses = {}
        if requests:
            _LOGGER.info("Submitting %d provider batch request(s) for direct SQL generation.", len(requests))
            responses = complete_batch(requests)
        for key, row in rows:
            if key in requests:
                response = responses.get(key)
                if response is None:
                    response = LLMError(f"The provider batch did not return a result for {key}.")
                row.update(response_fields(response))
            yield row


def run_batch(
    input_jsonl: str | Path,
    output_csv: str | Path,
    llm: Callable[[list[dict[str, str]]], str | LLMResponse],
    *,
    debug_sample: bool = False,
    start_index: int | None = None,
    end_index: int | None = None,
    specification_field: str = "question",
    id_field: str = "id",
    prompt: str | None = None,
) -> dict[str, int]:
    """Process the selected records and publish one CSV with one row per record."""
    record_range = validate_record_range(start_index, end_index)
    if record_range is not None and debug_sample:
        raise ValueError("Record ranges cannot be combined with sampling.")
    prompt = load_prompt(prompt)
    source_path = Path(input_jsonl)
    output_path = Path(output_csv)
    if source_path.resolve() == output_path.resolve():
        raise ValueError("The input JSONL and output CSV must be different files.")
    if output_path.exists() and not output_path.is_file():
        raise ValueError(f"Output CSV path is not a file: {output_path}")

    def prepare(line_number, line):
        return _prepare_row(line_number, line, specification_field, id_field, prompt)

    counts = {"records": 0, "generated": 0, "errors": 0}
    with source_path.open(encoding="utf-8-sig") as source:
        records = _nonblank_records(source)
        if record_range is not None:
            records = _select_record_range(records, *record_range)
            _LOGGER.info("Selected nonblank input records %d-%d", *record_range)
        if debug_sample:
            records = _select_records_by_word_count(records, specification_field, longest_only=False)
            _LOGGER.info("Selected %d record(s) by specification length", len(records))

        if isinstance(llm, LLMClient):
            complete, complete_batch = llm.complete, llm.batch_completion()
        else:
            complete, complete_batch = llm, None
        rows = (_standard_rows(records, prepare, complete) if complete_batch is None
                else _provider_rows(records, prepare, complete_batch))

        output_path.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(dir=output_path.parent) as directory:
            staged = Path(directory) / "results.csv"
            with staged.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=CSV_COLUMNS)
                writer.writeheader()
                for row in rows:
                    for column in ("prompt", "create_queries"):
                        if column in row:
                            row[column] = json.dumps(row[column], ensure_ascii=False)
                    writer.writerow(row)
                    counts["records"] += 1
                    counts["generated" if row["status"] == "generated" else "errors"] += 1
            if not counts["records"]:
                raise ValueError("Input JSONL contains no records.")
            staged.replace(output_path)
    return counts
