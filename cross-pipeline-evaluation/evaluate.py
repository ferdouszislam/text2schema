#!/usr/bin/env python3
"""Compare table and column matches, timings, and tokens across saved pipeline runs."""

import argparse
import csv
from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

from dotenv import load_dotenv

MODULE_DIR = Path(__file__).resolve().parent
ROOT = MODULE_DIR.parent
RESULTS = MODULE_DIR / "results"
sys.path[:0] = (str(ROOT), str(ROOT / "verifier-pipeline-evaluation"))

from render_comparison import render_comparison
from saved_runs import TARGET_DATASET, read_run, read_targets, summarize_run
from schema_matches import score_schema_pairs
from util.similarity import similarity_judge_from_env


@dataclass(frozen=True)
class Run:
    folder: Path
    alias: str
    pipeline: str


def evaluate(runs, output_root, *, judge=None):
    started = datetime.now(timezone.utc)
    targets = read_targets(TARGET_DATASET)
    run_records = []
    for run in runs:
        print(f"Reading {run.alias} from {run.folder}", flush=True)
        run_records.append(read_run(run.folder, targets))

    records = [record for group in run_records for record in group]
    print(f"Scoring {len(records)} records across {len(runs)} runs", flush=True)
    cases = [(record["generated_schema"], record["target_schema"] or {}) for record in records]
    for record, matches in zip(records, score_schema_pairs(cases, judge), strict=True):
        record.update(matches)

    summaries = [
        {
            "pipeline": run.pipeline,
            "model": run.folder.name,
            "alias": run.alias,
            **summarize_run(group),
        }
        for run, group in zip(runs, run_records, strict=True)
    ]
    similarity_enabled = judge is not None
    metrics = {"similarity_enabled": similarity_enabled, "runs": summaries}
    output_root.mkdir(parents=True, exist_ok=True)
    destination = output_root / started.strftime("%Y-%m-%d_%H-%M-%S-%fZ")
    with TemporaryDirectory(prefix=".evaluation-", dir=output_root) as staged:
        stage = Path(staged)
        with (stage / "evaluation_metrics.json").open("w", encoding="utf-8") as output:
            json.dump(metrics, output, ensure_ascii=False, indent=2, allow_nan=False)
            output.write("\n")
        render_comparison(stage, summaries, similarity_enabled=similarity_enabled)
        stage.rename(destination)
    return destination


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--run", nargs=3, metavar=("FOLDER", "ALIAS", "PIPELINE"), action="append", required=True,
        help="Model result folder containing results.csv, graph alias, and pipeline name. Repeat for each run.",
    )
    parser.add_argument(
        "--similarity", action=argparse.BooleanOptionalAction,
        help="Enable or disable similarity judging. By default, use EVALUATION_ENABLE_SIMILARITY.",
    )
    parser.add_argument(
        "--output-root", type=Path, default=RESULTS, help="Parent directory for timestamped results.",
    )
    args = parser.parse_args(argv)

    selections = [(folder, alias.strip(), pipeline.strip()) for folder, alias, pipeline in args.run]
    if any(not folder or not alias or not pipeline for folder, alias, pipeline in selections):
        parser.error("Each --run needs a folder, nonempty alias, and pipeline name.")
    if len({alias for _, alias, _ in selections}) != len(selections):
        parser.error("Each --run needs a distinct graph alias.")

    load_dotenv(ROOT / ".env")
    try:
        runs = [Run(Path(folder).resolve(), alias, pipeline) for folder, alias, pipeline in selections]
        judge, _ = similarity_judge_from_env(enabled=args.similarity)
        destination = evaluate(runs, args.output_root, judge=judge)
    except (OSError, csv.Error, ValueError, RuntimeError) as error:
        print(f"Evaluation failed. {error}", file=sys.stderr)
        return 1
    print(f"Evaluation saved to {destination}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
