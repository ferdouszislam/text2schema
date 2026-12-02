"""T40: event-key rule at compile time, measured on the tuning split.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t40_event_key.py
On the tuning split, 52 of 82 gold tables with two or more foreign keys and a time column
are keyed by those foreign keys plus the time (T36). The rule: such a contract table gets
PRIMARY KEY (its foreign-key columns, its first time or date column), unless another table
references its current primary key.
"""

import json
from pathlib import Path

from t35_fewshot import ITEMS, scores

from t2s.model import Contract, Key


def event_keys(c: Contract) -> Contract:
    keys = list(c.keys)
    referenced = {(i.to_table, tuple(i.to_attrs)) for i in c.inclusions}
    for t in dict.fromkeys(a.table for a in c.attributes):
        incs = [i for i in c.inclusions if i.from_table == t]
        times = [a.name for a in c.attributes if a.table == t
                 and any(w in a.name.lower() for w in ("time", "date"))]  # fmt: skip
        pk = next((k for k in keys if k.table == t and k.primary), None)
        if len(incs) < 2 or not times or (pk and (t, tuple(pk.attrs)) in referenced):
            continue
        cols = list(dict.fromkeys([a for i in incs for a in i.from_attrs] + times[:1]))
        keys = [k for k in keys if not (k.table == t and k.primary)]
        keys.append(Key(table=t, attrs=cols, primary=True))
    return c.model_copy(update={"keys": keys})


def gold_shapes() -> dict[str, int]:
    """Count how gold keys tables with two or more foreign keys and a time column."""
    out: dict[str, int] = {}
    for it in ITEMS:
        for t in it.gold_schema.tables:
            fk = {a for i in t.inclusions for a in i.from_attrs}
            times = {
                a.name for a in t.attributes if any(w in a.name.lower() for w in ("time", "date"))
            }
            if len(t.inclusions) < 2 or not times:
                continue
            pk = next((set(k.attrs) for k in t.keys if k.primary), set())
            if not pk:
                k = "no primary key"
            elif pk <= fk | times and pk & times:
                k = "foreign keys plus time"
            elif pk <= fk:
                k = "foreign keys only"
            else:
                k = "own id"
            out[k] = out.get(k, 0) + 1
    return out


def load(path: str, key: str | None) -> list[Contract | None]:
    if key is None:
        return [
            Contract.model_validate(c) if c else None for c in json.loads(Path(path).read_text())
        ]
    recs = {json.loads(ln)["item_id"]: json.loads(ln) for ln in Path(path).read_text().splitlines()}
    return [Contract.model_validate(c) if (c := recs.get(it.item_id, {}).get(key)) else None
            for it in ITEMS]  # fmt: skip


if __name__ == "__main__":
    sets = {"base": load("results/tune-base.items.jsonl", "contract"),
            "few-shot": load("results/t35_fewshot_contracts.json", None)}  # fmt: skip
    lines = ["# T40 event-key rule (tuning split, compiled)", "",
             "| contracts | no_nn name | full name | no_nn content | full content | T28 score |",
             "|---|---|---|---|---|---|"]  # fmt: skip
    for name, cs in sets.items():
        for tag, fix in (("", False), (" + event keys", True)):
            s = [scores(event_keys(c) if fix and c else c, i) for i, c in enumerate(cs)]
            means = [sum(r[j] for r in s) / len(s) for j in range(5)]
            lines.append(f"| {name}{tag} | " + " | ".join(f"{x:.3f}" for x in means) + " |")
    lines += [
        "",
        "Gold tables (tuning split) with two or more foreign keys and a time column, by key:",
        "",
    ]
    lines += [f"- {k}: {v}" for k, v in sorted(gold_shapes().items())]
    Path("results/summaries/t40_event_key.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
