"""Summarize the saved contract-pipeline runs for the report.

For each run in contract-pipeline/results it prints exact table and column
match (the evaluator's rule), final status counts, the attempt at which
contracts passed, the failing checks of contracts that never passed, and mean
tokens and seconds per specification. No LLM is called.
Run from the repository root:
  python verifier-pipeline-evaluation/contract_summary.py
"""

import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import fmean

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "verifier-pipeline-evaluation")]
from saved_runs import TARGET_DATASET, read_run, read_targets  # noqa: E402
from schema_matches import score_schema_pairs  # noqa: E402

csv.field_size_limit(10**9)
RUNS = ("qwen3.5-9b-q4_K_M-contract", "qwen3.5-9b-q4_K_M-contract-nf",
        "qwen3.8-27b-q8_0-contract", "qwen3.8-27b-q8_0-contract-nf")


def main():
    targets = read_targets(TARGET_DATASET)
    for name in RUNS:
        folder = ROOT / "contract-pipeline/results" / name
        records = read_run(folder, targets)
        scores = score_schema_pairs([(r["generated_schema"], r["target_schema"] or {}) for r in records], None)
        rows = list(csv.DictReader((folder / "results.csv").open(encoding="utf-8-sig", newline="")))
        attempts = defaultdict(list)
        for row in rows:
            if row["stage"] == "schema":
                attempts[row["spec_id"]].append(row)
        final = [max(v, key=lambda r: int(r["iteration"])) for v in attempts.values()]
        failing = Counter()
        for row in final:
            if row["status"] != "verified" and row["verification"]:
                failing.update(k for k, c in json.loads(row["verification"]).get("checks", {}).items() if not c.get("passed"))
        print(f"## {name}")
        print(f"table match {fmean(s['tables']['exact_pct'] for s in scores):.2f}, "
              f"column match {fmean(s['columns']['exact_pct'] for s in scores):.2f}")
        print("final status", dict(Counter(r["status"] for r in final)))
        print("passed at attempt", dict(Counter(int(r["iteration"]) for r in final if r["status"] == "verified")))
        print("failing checks of contracts that never passed", dict(failing))
        # Tokens and time as Ferdous Islam's evaluator measures them (saved_runs.measure_resources).
        print(f"mean tokens {fmean(r['tokens']['total'] for r in records):.2f}, "
              f"mean seconds {fmean(r['seconds']['total'] for r in records):.2f}\n")


if __name__ == "__main__":
    main()
