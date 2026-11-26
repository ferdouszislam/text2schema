"""T60: is the per-item reading of the paper PK and FK accuracy harsher than per table?

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t60_per_table.py \
       RUN [RUN ...]
The paper says that key accuracy is 1 only when the key sets are fully identical; it does
not say if that is per item or per table. T56 scored per item (pk_acc, fk_acc). Here, next
to it: pk_tab and fk_tab, the share of gold tables with a matched table and the same primary
key / the same foreign keys; and pk_any, the share of gold tables whose primary key is a key
(PRIMARY KEY or UNIQUE) of the matched table. Matchers as in T56 (bge-m3 upper, substring
lower). Then, per run on all items with the bge-m3 matcher: why the per-item PK fails.
"""

import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import ITEMS
from t56_rschema_metric import NONE, S, bge, schemas

from t2s.eval.rschema_metric import Names, pair, rschema_scores
from t2s.model import Schema
from t2s.run import tune_ids

COLS = ("pk_acc", "pk_tab", "pk_any", "fk_acc", "fk_tab")


def table(runs: dict[str, dict[str, Schema | None]], n: Names) -> list[str]:
    tune = set(tune_ids(list(ITEMS), S.split_size, S.split_seed))
    out = [
        "| run | split | items | " + " | ".join(COLS) + " |",
        "|---|---|---|" + "---|" * len(COLS),
    ]
    for split, keep in (("all", set(ITEMS)), ("held-out", set(ITEMS) - tune), ("tuning", tune)):
        for name, got in runs.items():
            sc = [rschema_scores(got[i], ITEMS[i].gold_schema, n) for i in sorted(keep & set(got))]
            cells = " | ".join(f"{100 * sum(s[m] for s in sc) / len(sc):.1f}" for m in COLS)
            out.append(f"| {name} | {split} | {len(sc)} | {cells} |")
    return out


def why(got: dict[str, Schema | None], n: Names) -> str:
    """Return counts of the items by the number of gold tables with a wrong primary key."""
    c: Counter[str] = Counter()
    for i, s in got.items():
        g = ITEMS[i].gold_schema
        r = rschema_scores(s, g, n)
        if r["pk_acc"] == 1.0:
            c["PK correct"] += 1
        elif s is None:
            c["no schema"] += 1
        else:
            tm = pair([t.name for t in s.tables], [t.name for t in g.tables], n)
            bad = round((1 - r["pk_tab"]) * len(g.tables)) - (len(g.tables) - len(tm))
            extra = len(s.tables) - len(tm)
            c["all matched tables have the gold PK; a table is missing or extra" if bad == 0
              else f"{min(bad, 3)}{'+' if bad >= 3 else ''} matched table(s) with another PK"
              + (", and a table missing or extra" if extra or len(tm) < len(g.tables) else "")
              ] += 1  # fmt: skip
    return "; ".join(f"{k}: {v}" for k, v in sorted(c.items()))


if __name__ == "__main__":
    runs = {r: schemas(r) for r in sys.argv[1:]}
    names = bge(runs)
    text = "\n".join(["# T60 paper PK and FK accuracy: per item (T56) against per table", "",
                      "## Matcher: bge-m3 cosine >= 0.6, exact names, common substring >= 0.75",
                      "", *table(runs, names), "",
                      "## Matcher: exact names and common substring >= 0.75 only", "",
                      *table(runs, NONE), "", "## Why per-item PK fails (all items, bge-m3)", "",
                      *[f"- {r}: {why(g, names)}" for r, g in runs.items()], ""])  # fmt: skip
    Path("results/summaries/t60_per_table.md").write_text(text)
    print(text)
