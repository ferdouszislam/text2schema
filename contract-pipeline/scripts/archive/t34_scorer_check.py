"""T34: gold pass with name-only table matching vs content matching, per configuration.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t34_scorer_check.py
"""

import json
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS, compile_contract

from t2s.align import align
from t2s.eval.metrics import contract_metrics
from t2s.model import Contract, Schema

ROWS = [("final-c2_f2", "loop"), ("final-c2_f2", "compiled"), ("final-c3", "loop"),
        ("full-c1", "loop"), ("full-c4", "loop")]  # fmt: skip


def rate(run: str, how: str, content: bool) -> tuple[int, float, float]:
    n = nn = full = 0
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if how == "compiled":
            if not rec.get("contract"):
                continue
            gen = compile_contract(Contract.model_validate(rec["contract"]))
        else:
            if not rec.get("final_schema"):
                n += 1
                continue
            gen = Schema.model_validate(rec["final_schema"])
        gold = ITEMS[rec["item_id"]].gold_schema
        m = contract_metrics(gen, gold, align(gen, gold, EMBED, content=content), 3, 10)
        n, nn, full = n + 1, nn + m["gold_pass_no_nn"], full + m["gold_pass_full"]
    return n, nn / n, full / n


if __name__ == "__main__":
    lines = ["# T34 scorer check: table matching by name only vs by content", "",
             "| run | schema | items | no_nn name | no_nn content | full name | full content |",
             "|---|---|---|---|---|---|---|"]  # fmt: skip
    for run, how in ROWS:
        n, a, b = rate(run, how, False)
        _, c, d = rate(run, how, True)
        lines.append(f"| {run} | {how} | {n} | {a:.3f} | {c:.3f} | {b:.3f} | {d:.3f} |")
    Path("results/summaries/t34_scorer_check.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
