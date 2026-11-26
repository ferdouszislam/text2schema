"""T42: paired tests on the held-out contracts of T41 against the base prompt.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t42_heldout_tests.py
Exact McNemar on gold_pass_no_nn and gold_pass_full (content table matching, compiled),
plus attribute F1 and table accuracy (attr_prf) and the T28 score per prompt.
"""

import json
from math import comb
from pathlib import Path

import t35_fewshot
from attr_prf import attr_prf
from t30_compile_contract import EMBED, compile_contract

from t2s.config import load_settings
from t2s.data import rschema
from t2s.model import Contract
from t2s.run import select_items

S = load_settings(split="heldout")
ITEMS = select_items(rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl"), S)


def mcnemar(b: int, c: int) -> float:
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


def main() -> None:
    t35_fewshot.ITEMS = ITEMS
    sets = json.loads(Path("results/t41_contracts_heldout.json").read_text())
    per: dict[str, list[list[float]]] = {}
    for name, raw in sets.items():
        cs = [Contract.model_validate(c) if c else None for c in raw]
        rows = []
        for i, c in enumerate(cs):
            s = t35_fewshot.scores(c, i)
            a = list(attr_prf(compile_contract(c), ITEMS[i].gold_schema, EMBED)) if c else [0.0] * 4
            rows.append([s[2], s[3], s[4], a[2], a[3]])
        per[name] = rows
    base = per["base prompt"]
    lines = [f"# T42 held-out paired tests ({len(ITEMS)} items, compiled, content matching)", "",
             "| prompt | no_nn | strict | T28 | attr F1 | table acc | no_nn vs base (+/-, p) |"
             " strict vs base (+/-, p) |", "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for name, rows in per.items():
        m = [sum(r[j] for r in rows) / len(rows) for j in range(5)]
        tests = []
        for j in (0, 1):
            b = sum(r[j] > q[j] for r, q in zip(rows, base, strict=True))
            c = sum(q[j] > r[j] for r, q in zip(rows, base, strict=True))
            tests.append(f"{b}/{c}, p = {mcnemar(b, c):.3f}")
        lines.append(
            f"| {name} | " + " | ".join(f"{x:.3f}" for x in m) + f" | {tests[0]} | {tests[1]} |"
        )
    Path("results/summaries/t42_heldout_tests.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
