"""T26: cost and failure statistics of the reasoning runs, from runs.db and run results.

Run: uv run python scripts/archive/t26_reasoning_stats.py
Per run: uncached contract calls (count, mean latency, mean output tokens), items with an
error by type, gold pass no_nn over all items and over items that have a contract.
"""

import json
import sqlite3
from collections import Counter
from pathlib import Path

RUNS = ["tune-base", "tune-t8-reason", "tune-t15-reason-cite", "tune-t16-cite"]
RUNS += ["tune-t17-reason-narrow", "tune-t18-narrow", "tune-t19-reason-names", "tune-t11-names"]
OUT = Path("results/summaries/t26_reasoning_stats.md")


def calls(db: sqlite3.Connection, run: str) -> str:
    q = ("select count(*), avg(latency_s), avg(tokens_out) from llm_calls where run_id = ? "
         "and purpose = 'contract' and cached = 0 and outcome = 'ok'")  # fmt: skip
    n, lat, tok = db.execute(q, (run,)).fetchone()
    return f"{n} | {lat or 0:.1f} | {tok or 0:.0f}"


def outcome(run: str) -> str:
    items = json.loads(Path(f"results/{run}.json").read_text())["items"]
    errs = Counter((x.get("error") or "").split(":")[0] for x in items if x["status"] == "error")
    sc = json.loads(Path(f"results/summaries/{run}.scores.json").read_text())["items"]
    # an item with an error fails, as in eval/report._pass_rate (Q15)
    ok = [x for x in sc if x["status"] != "error"]
    passed = {x["item_id"] for x in ok if x.get("contract", {}).get("gold_pass_no_nn")}
    with_c = {x["item_id"] for x in items if x.get("contract")}
    err = ", ".join(f"{k} {v}" for k, v in errs.most_common()) or "none"
    return (f"{err} | {len(passed) / len(items):.3f} | "
            f"{len(passed & with_c) / max(len(with_c), 1):.3f} ({len(with_c)})")  # fmt: skip


if __name__ == "__main__":
    db = sqlite3.connect("results/runs.db")
    lines = ["# T26 reasoning runs: cost and failures (tuning split)", "",
             "| run | contract calls (uncached, ok) | mean latency s | mean output tokens | "
             "errors | gold pass no_nn | no_nn on items with a contract (n) |",
             "|---|---|---|---|---|---|---|"]  # fmt: skip
    lines += [f"| {r} | {calls(db, r)} | {outcome(r)} |" for r in RUNS]
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
