"""T43: final comparison of the configurations on the full set, by split.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t43_final.py
For each run: the final schema of each item, content table matching, errors count as fails
(Q15). Columns: gold pass no_nn, strict (gold_pass_full), attribute F1, table accuracy.
Paired exact McNemar (strict and no_nn) on the held-out split and on all items.
"""

import json
from pathlib import Path

from attr_prf import attr_prf
from t30_compile_contract import EMBED, ITEMS, mcnemar

from t2s.align import align
from t2s.config import load_settings
from t2s.eval.metrics import contract_metrics
from t2s.model import Schema
from t2s.run import tune_ids

RUNS = [
    "full-c1",
    "final-c2_f2",
    "full-c4",
    "final-c5-base",
    "final-c5-gepa",
    "final-c5-stack",
    "final-c3",
]
PAIRS = [("final-c5-base", "final-c2_f2"), ("final-c5-gepa", "final-c2_f2"),
         ("final-c5-gepa", "final-c5-base"), ("final-c5-stack", "final-c5-gepa"),
         ("final-c5-stack", "final-c2_f2")]  # fmt: skip
OUT = Path("results/summaries/t43_final.md")


def per_item(run: str) -> dict[str, list[float]]:
    out = {}
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        gold = ITEMS[rec["item_id"]].gold_schema
        if rec.get("status") == "error" or not rec.get("final_schema"):
            out[rec["item_id"]] = [0.0, 0.0, 0.0, 0.0]
            continue
        gen = Schema.model_validate(rec["final_schema"])
        m = contract_metrics(gen, gold, align(gen, gold, EMBED, content=True), 3, 10)
        _, _, f1, acc = attr_prf(gen, gold, EMBED)
        out[rec["item_id"]] = [float(m["gold_pass_no_nn"]), float(m["gold_pass_full"]), f1, acc]
    return out


def main() -> None:
    s = load_settings()
    tune = tune_ids(list(ITEMS), s.split_size, s.split_seed)
    res = {r: per_item(r) for r in RUNS if Path(f"results/{r}.items.jsonl").exists()}
    lines = ["# T43 final comparison (content table matching, errors count as fails)", ""]
    for split, keep in (("held-out", lambda i: i not in tune), ("tuning", lambda i: i in tune),
                        ("all", lambda i: True)):  # fmt: skip
        lines += [f"## {split}", "", "| run | items | no_nn | strict | attr F1 | table acc |",
                  "|---|---|---|---|---|---|"]  # fmt: skip
        for r, d in res.items():
            v = [x for i, x in d.items() if keep(i)]
            m = [sum(x[j] for x in v) / len(v) for j in range(4)]
            lines.append(f"| {r} | {len(v)} | " + " | ".join(f"{x:.3f}" for x in m) + " |")
        lines.append("")
        for a, b in PAIRS:
            if a not in res or b not in res:
                continue
            ids = [i for i in res[a] if i in res[b] and keep(i)]
            for j, name in ((0, "no_nn"), (1, "strict")):
                w = sum(res[a][i][j] > res[b][i][j] for i in ids)
                lo = sum(res[b][i][j] > res[a][i][j] for i in ids)
                lines.append(f"- {a} vs {b}, {name}: {w} vs {lo}, p = {mcnemar(w, lo):.4f}")
        lines.append("")
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
