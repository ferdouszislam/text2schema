"""Extract and render evaluation metrics from saved text2schema runs."""

from collections import Counter
import csv
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from dotenv import load_dotenv

MODULE_DIR = Path(__file__).resolve().parent
ROOT = MODULE_DIR.parent
sys.path.insert(0, str(ROOT))

from render_reports import render_reports
from saved_runs import TARGET_DATASET, read_number, read_run, read_targets, summarize_run
from schema_matches import score_schema_pairs
from util.similarity import similarity_judge_from_env


PIPELINE_RESULTS = ROOT / "verifier-pipeline" / "results"
RESULTS = MODULE_DIR / "results"
MAX_SCHEMA_ATTEMPTS = 10
ITERATION_BINS = ("0", "1-5", "6-10", "exhausted", "early-stop", "errors")
UNVERIFIED_STATUSES = {"exhausted", "early-stop"}
VERIFICATION_CRITERIA = {
    "2NF": "2NF",
    "3NF": "3NF",
    "lossless_decomposition": "Lossless join",
    "dependency_preservation": "Dependency preservation",
}
PRE_VERIFIER_FEEDBACK_PREFIXES = ("Invalid relational schema.", "Attribute coverage failed.")


def model_folders(root, selection):
    available = {
        folder.name: folder for folder in sorted(root.iterdir())
        if folder.is_dir() and folder.name.lower() != "debug"
    }
    if selection:
        missing = [name for name in selection if name not in available]
        if missing:
            raise ValueError(f"Unknown evaluation model folders: {', '.join(missing)}")
    folders = [available[name] for name in selection] if selection else list(available.values())
    if not folders:
        raise ValueError(f"No model folders found under {root}.")
    return folders


def required_iteration_result(status, iteration):
    """Return the LLM revision count for a verified proposal and its chart group."""
    if status == "error":
        return None, "errors"
    if iteration is not None and 1 <= iteration <= MAX_SCHEMA_ATTEMPTS:
        if status in UNVERIFIED_STATUSES:
            return None, "exhausted" if iteration == MAX_SCHEMA_ATTEMPTS else "early-stop"
        if status == "verified":
            revisions = iteration - 1
            if revisions == 0:
                return revisions, "0"
            return revisions, "1-5" if revisions <= 5 else "6-10"
    raise ValueError(f"Unexpected final status or iteration: {status!r}, {iteration!r}.")


def read_verification_checks(value):
    """Read pass/fail outcomes for the final proposal, with null for missing checks."""
    report = json.loads(value) if value.strip() else None
    if report is not None and not isinstance(report, dict):
        raise ValueError("Expected a JSON object for the verification report.")
    checks = report.get("checks") if report else None
    if checks is not None and not isinstance(checks, dict):
        raise ValueError("Expected a JSON object for verification checks.")
    outcomes = {}
    for criterion in VERIFICATION_CRITERIA:
        check = checks.get(criterion) if checks else None
        if check is not None and not isinstance(check, dict):
            raise ValueError(f"Expected a JSON object for the {criterion} verification check.")
        passed = check.get("passed") if check else None
        if passed is not None and type(passed) is not bool:
            raise ValueError(f"Expected a Boolean pass result for the {criterion} verification check.")
        outcomes[criterion] = passed
    return outcomes


def pre_verifier_rejection(row):
    """Return recorded schema-validation feedback when the verifier was skipped."""
    if (row["stage"] != "schema" or row["verification"].strip() not in ("", "null")
            or row["verification_seconds"].strip()):
        return None
    feedback = row["feedback"].strip()
    return feedback if feedback.startswith(PRE_VERIFIER_FEEDBACK_PREFIXES) else None


def _verifier_terminal_metrics(row):
    status = row["status"]
    iteration = read_number(row["iteration"], int)
    required_iterations, iteration_bin = required_iteration_result(status, iteration)
    unverified = status in UNVERIFIED_STATUSES
    return {
        "terminal_iteration": iteration,
        "required_iterations": required_iterations,
        "required_iteration_bin": iteration_bin,
        "final_verification_checks": read_verification_checks(row["verification"]) if unverified else None,
        "pre_verifier_rejection": pre_verifier_rejection(row) if unverified else None,
    }


def read_model(folder, targets):
    return read_run(
        folder, targets,
        terminal_fields=("verification", "verification_seconds", "feedback"),
        terminal_metrics=_verifier_terminal_metrics,
    )


def summarize_unverified_criteria(records):
    unverified = [record for record in records if record["status"] in UNVERIFIED_STATUSES]
    checks = [record["final_verification_checks"] for record in unverified]
    failed = {
        criterion: sum(check[criterion] is False for check in checks) for criterion in VERIFICATION_CRITERIA
    }
    failed["others"] = sum(record["pre_verifier_rejection"] is not None for record in unverified)
    return {
        "record_count": len(unverified),
        "failed_counts": failed,
        "unavailable_counts": {
            criterion: sum(check[criterion] is None for check in checks) for criterion in VERIFICATION_CRITERIA
        },
    }


def summarize_model(model, records):
    counts = Counter(record["required_iteration_bin"] for record in records)
    summary = summarize_run(records)
    return {
        "model": model,
        "record_count": summary.pop("record_count"),
        "required_iteration_counts": {group: counts[group] for group in ITERATION_BINS},
        "unverified_criteria": summarize_unverified_criteria(records),
        **summary,
    }


def save_json(path, value):
    with path.open("w", encoding="utf-8") as output:
        json.dump(value, output, ensure_ascii=False, indent=2, allow_nan=False)
        output.write("\n")


def evaluate(folders, target_dataset, output_root, *, judge=None, similarity_model=None):
    started = datetime.now(timezone.utc)
    targets = read_targets(target_dataset)
    model_records = {}
    for folder in folders:
        print(f"Reading {folder.name}", flush=True)
        model_records[folder.name] = read_model(folder, targets)
    records = [record for records in model_records.values() for record in records]
    print(f"Scoring {len(records)} specifications across {len(folders)} model folders", flush=True)
    cases = [(record["generated_schema"], record["target_schema"] or {}) for record in records]
    for record, matches in zip(records, score_schema_pairs(cases, judge), strict=True):
        record.update(matches)

    summary = {
        "started_at": started.isoformat(),
        "target_dataset": str(target_dataset.relative_to(ROOT) if target_dataset.is_relative_to(ROOT) else target_dataset),
        "similarity_enabled": judge is not None,
        "similarity_model": similarity_model,
        "required_iteration_bins": list(ITERATION_BINS),
        "verification_criteria": {**VERIFICATION_CRITERIA, "others": "Others"},
        "models": [summarize_model(model, rows) for model, rows in model_records.items()],
    }
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / started.strftime("%Y-%m-%d_%H-%M-%S-%fZ")
    with TemporaryDirectory(prefix=".evaluation-", dir=output_root) as staged:
        stage = Path(staged)
        save_json(stage / "evaluation_metrics.json", summary)
        save_json(stage / "per_record_metrics.json", model_records)
        if judge is not None:
            save_json(stage / "similarity_decisions.json", judge.decisions())
        render_reports(stage)
        stage.rename(destination)
    return destination


def main():
    load_dotenv(ROOT / ".env")
    try:
        names = dict.fromkeys(name.strip() for name in os.getenv("EVALUATION_MODELS", "").split(",") if name.strip())
        folders = model_folders(PIPELINE_RESULTS, names)
        judge, model = similarity_judge_from_env()
        destination = evaluate(folders, TARGET_DATASET, RESULTS, judge=judge, similarity_model=model)
    except (OSError, csv.Error, ValueError, RuntimeError) as error:
        print(f"Evaluation failed. {error}", file=sys.stderr)
        return 1
    print(f"Evaluation saved to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
