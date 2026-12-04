"""T57: what does the Z3 feedback loop change? Round 0 against the final schema of loop runs.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t57_z3_value.py RUN [RUN ...]
Round 0 is the first schema, before any Z3 feedback; final is the schema after the loop. C2
checks against the LLM contract; C3 gives the gold columns and checks against the gold
contract. C5 is not here: its Z3 check never changes the schema. Metrics (content table
matching, errors count as fails): strict (gold_pass_full), no_nn (gold_pass_no_nn), and the
paper PK and FK accuracy (exact names and common substring only). Paired exact McNemar test
on strict, round 0 against final.
"""

import json
import sys
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS, mcnemar

from t2s.align import align
from t2s.config import load_settings
from t2s.eval.metrics import contract_metrics
from t2s.eval.rschema_metric import Names, rschema_scores
from t2s.model import Schema
from t2s.run import tune_ids

S = load_settings()
NONE = Names(lambda _: set(), lambda a, b: 0.0)


def scores(raw: dict | None, iid: str) -> list[float]:  # type: ignore[type-arg]
    """Return [strict, no_nn, PK acc, FK acc] of one schema; 0 for no schema."""
    if not raw:
        return [0.0] * 4
    gen, gold = Schema.model_validate(raw), ITEMS[iid].gold_schema
    m = contract_metrics(gen, gold, align(gen, gold, EMBED, content=True), 3, 10)
    p = rschema_scores(gen, gold, NONE)
    return [float(m["gold_pass_full"]), float(m["gold_pass_no_nn"]), p["pk_acc"], p["fk_acc"]]


def compare(run: str, keep: set[str]) -> list[str]:
    """Return table rows for round 0 and final of one run on the kept items."""
    first, last, changed = {}, {}, 0
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["item_id"] not in keep:
            continue
        r0 = r["rounds"][0]["schema_out"] if r.get("rounds") else None
        fin = r.get("final_schema") if r.get("status") != "error" else None
        first[r["item_id"]], last[r["item_id"]] = (
            scores(r0, r["item_id"]),
            scores(fin, r["item_id"]),
        )
        changed += r0 != fin
    n = len(first)
    b = sum(first[i][0] > last[i][0] for i in first)
    c = sum(last[i][0] > first[i][0] for i in first)
    rows = []
    for name, d in (("round 0", first), ("final", last)):
        mean = [sum(v[k] for v in d.values()) / n for k in range(4)]
        rows.append(f"| {run} | {name} | {n} | " + " | ".join(f"{x:.3f}" for x in mean) + " |")
    return [*rows, f"| {run} | changed by loop: {changed}; strict lost / gained {b} / {c}, "
                   f"p = {mcnemar(b, c):.4f} | | | | | |"]  # fmt: skip


if __name__ == "__main__":
    tune = set(tune_ids(list(ITEMS), S.split_size, S.split_seed))
    lines = ["# T57 Z3 feedback loop: round 0 against final (held-out, 281 items)", "",
             "| run | schema | items | strict | no_nn | PK acc | FK acc |",
             "|---|---|---|---|---|---|---|"]  # fmt: skip
    for run in sys.argv[1:]:
        lines += compare(run, set(ITEMS) - tune)
    text = "\n".join([*lines, ""])
    Path("results/summaries/t57_z3_value.md").write_text(text)
    print(text)
