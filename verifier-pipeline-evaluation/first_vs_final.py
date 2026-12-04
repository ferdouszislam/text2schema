"""Exact match of the verifier pipeline's first proposal and final schema.

Both are scored on the specifications that reached a first proposal, with the
evaluator's exact rule. First proposals come from base-from-verifier-pipeline.
Run from the repository root:
  python verifier-pipeline-evaluation/first_vs_final.py
"""

import sys
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "verifier-pipeline-evaluation")]
from saved_runs import TARGET_DATASET, read_run, read_targets  # noqa: E402
from schema_matches import score_schema_pairs  # noqa: E402

MODELS = ("qwen3.5-9b-q4_K_M", "qwen3.8-27b-q8_0", "qwen3.5-35b-a3b-q8_0")


def scores(folder, targets):
    records = read_run(ROOT / folder, targets)
    pairs = score_schema_pairs([(r["generated_schema"], r["target_schema"] or {}) for r in records], None)
    return {r["spec_id"]: p for r, p in zip(records, pairs)}


def main():
    targets = read_targets(TARGET_DATASET)
    print("| Model | Specs | First tables | Final tables | First columns | Final columns |")
    print("|---|---:|---:|---:|---:|---:|")
    for model in MODELS:
        first = scores(f"base-from-verifier-pipeline/results/{model}", targets)
        final = scores(f"verifier-pipeline/results/{model}", targets)
        ids = sorted(first)
        mean = lambda d, kind: fmean(d[i][kind]["exact_pct"] for i in ids)
        print(f"| {model} | {len(ids)} | {mean(first, 'tables'):.2f} | {mean(final, 'tables'):.2f} | "
              f"{mean(first, 'columns'):.2f} | {mean(final, 'columns'):.2f} |")


if __name__ == "__main__":
    main()
