"""T37: drop non-primary UNIQUE keys at compile time, measured on the tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t37_unique.py
T32 found UNIQUE keys 80% wrong by gold on tuning and held-out items together. This checks
the rule on the tuning split alone (tune-base contracts), so held-out can confirm it later.
Variants: keep all keys; drop UNIQUE keys unless the description has the word "unique".
"""

import json
from pathlib import Path

from t35_fewshot import ITEMS, scores

from t2s.model import Contract


def strip(c: Contract, desc: str) -> Contract:
    if "unique" in desc.lower():
        return c
    keys = [k for k in c.keys if k.primary]
    return c.model_copy(update={"keys": keys, "fds": []})


if __name__ == "__main__":
    recs = {json.loads(ln)["item_id"]: json.loads(ln) for ln in
            Path("results/tune-base.items.jsonl").read_text().splitlines()}  # fmt: skip
    base = [Contract.model_validate(c) if (c := recs.get(it.item_id, {}).get("contract")) else None
            for it in ITEMS]  # fmt: skip
    drop = [strip(c, it.description) if c else None for c, it in zip(base, ITEMS, strict=True)]
    rows = {"keep UNIQUE": base, "drop UNIQUE unless text says unique": drop}
    lines = ["# T37 UNIQUE policy (tuning split, tune-base contracts, compiled)", "",
             "| contracts | no_nn name | full name | no_nn content | full content | T28 score |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    per = {}
    for k, cs in rows.items():
        per[k] = [scores(c, i) for i, c in enumerate(cs)]
        means = [sum(r[j] for r in per[k]) / len(per[k]) for j in range(5)]
        lines.append(f"| {k} | " + " | ".join(f"{x:.3f}" for x in means) + " |")
    a, b = per["drop UNIQUE unless text says unique"], per["keep UNIQUE"]
    for j, name in ((2, "no_nn content"), (3, "full content")):
        wins = sum(x[j] > y[j] for x, y in zip(a, b, strict=True))
        losses = sum(y[j] > x[j] for x, y in zip(a, b, strict=True))
        lines.append(f"\n{name}: only drop {wins}, only keep {losses}")
    n_unique = sum(len([k for k in c.keys if not k.primary]) for c in base if c)
    lines.append(f"\nUNIQUE keys in tune-base contracts: {n_unique}; descriptions with 'unique': "
                 f"{sum('unique' in it.description.lower() for it in ITEMS)}")  # fmt: skip
    Path("results/summaries/t37_unique.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
