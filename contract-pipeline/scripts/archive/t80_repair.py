"""T80: change one rule of a design for each example that it fails; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t80_repair.py VARIANT
The step "repair" changes the stored contract of one item, with no model call of its own:
  1. The examples are those of T78 for the design (two model calls; cached for the stored
     design). The anchors are the examples that the design passes.
  2. For each example that the design fails, the possible changes are:
     "accept" (the design refuses data that the text allows): drop one NOT NULL rule; drop
       one unique rule; replace a primary key of two or more columns that no foreign key
       refers to with an identifier column.
     "reject" (the design stores data that the text forbids): a unique rule on one column
       that has the same value in two rows of the example; a foreign key from one column to a
       one-column primary key, when a value of the column is not in that key in the example
       and is in that key in some "accept" example.
  3. A change is good when the design then passes the example and still passes each anchor.
     With exactly one good change, the contract takes it and the example joins the anchors.
     With none or more than one, the contract stays (a rule on values has no change here).
The variants and the report are those of T72 (judged pass of the frozen rubric judge):
  repair  the step alone
  stack7  retry, repair, links2, orphans, ref_ids
Also printed: the failed examples by kind and by the number of good changes.
"""

import sys
from collections import Counter
from pathlib import Path

import t72_loop as loop
from t78_examples import Example, complete, instance, item

from t2s.compile import compile_contract
from t2s.eval.sqlite_check import accepts
from t2s.model import Attribute, Contract, Inclusion, Instance, Key

STATS: Counter[str] = Counter()
Test = tuple[Example, Instance]


def passes(c: Contract, t: Test) -> bool:
    """Return True when the design of the contract passes the example."""
    s = compile_contract(c)
    ok = accepts(s, complete(t[1], s) if t[0]["kind"] == "accept" else t[1])
    return bool(ok == (t[0]["kind"] == "accept"))


def loosen(c: Contract) -> list[Contract]:
    """Return the contracts with one rule less: a NOT NULL, a unique rule, or a wide key."""
    out = [c.model_copy(update={"not_nulls": [m for m in c.not_nulls if m != n]})
           for n in c.not_nulls]  # fmt: skip
    for k in c.keys:
        keys = [x for x in c.keys if x != k]
        used = any(i.to_table == k.table and i.to_attrs == k.attrs for i in c.inclusions)
        name, attrs = f"{k.table}_id", list(c.attributes)
        if not k.primary:
            out.append(c.model_copy(update={"keys": keys}))
        elif len(k.attrs) > 1 and not used and all((a.table, a.name) != (k.table, name)
                                                   for a in attrs):  # fmt: skip
            attrs.insert(next(n for n, a in enumerate(attrs) if a.table == k.table),
                         Attribute(table=k.table, name=name, dtype="int"))  # fmt: skip
            keys.append(Key(table=k.table, attrs=[name], primary=True))
            out.append(c.model_copy(update={"attributes": attrs, "keys": keys}))
    return out


def _col(x: Instance, table: str, col: str) -> set[int]:
    return {r[col] for r in x.rows.get(table, [])}


def tighten(c: Contract, inst: Instance, good: list[Instance]) -> list[Contract]:
    """Return the contracts with one more rule that the rows of the example can break."""
    out = []
    pks = [(k.table, k.attrs[0]) for k in c.keys if k.primary and len(k.attrs) == 1]
    for t, rows in inst.rows.items():
        for a in rows[0] if rows else ():
            vals = [r[a] for r in rows if r[a] != -1]
            if len(vals) > len(set(vals)) and all((k.table, k.attrs) != (t, [a]) for k in c.keys):
                new = Key(table=t, attrs=[a], primary=False)
                out.append(c.model_copy(update={"keys": [*c.keys, new]}))
            for u, p in pks:
                seen = any(r[a] in _col(g, u, p) for g in good for r in g.rows.get(t, []))
                inc = Inclusion(from_table=t, from_attrs=[a], to_table=u, to_attrs=[p])
                if (
                    (u, p) != (t, a)
                    and seen
                    and set(vals) - _col(inst, u, p)
                    and all((i.from_table, i.from_attrs) != (t, [a]) for i in c.inclusions)
                ):
                    out.append(c.model_copy(update={"inclusions": [*c.inclusions, inc]}))
    return out


def repair(iid: str, c: Contract) -> Contract:
    """Return the contract after one change for each failed example with one good change."""
    s = compile_contract(c)
    tests = [(e, i) for e, _ in item(iid, s) if (i := instance(e, s))]
    anchors = [t for t in tests if passes(c, t)]
    good = [t[1] for t in anchors if t[0]["kind"] == "accept"]
    for t in [t for t in tests if t not in anchors]:
        kind = t[0]["kind"]
        options = loosen(c) if kind == "accept" else tighten(c, t[1], good)
        ok = [n for n in options if passes(n, t) and all(passes(n, a) for a in anchors)]
        STATS[f"{kind}, {min(len(ok), 2)} good"] += 1
        if len(ok) == 1:
            c, anchors = ok[0], [*anchors, t]
    return c


loop.STEPS["repair"] = repair
loop.VARIANTS["repair"] = ("repair",)
loop.VARIANTS["stack7"] = ("retry", "repair", "links2", "orphans", "ref_ids")

if __name__ == "__main__":
    name = sys.argv[1]
    lines = loop.main(name, None)
    by = ", ".join(f"{k}: {n}" for k, n in sorted(STATS.items()))
    text = "\n".join([f"# T80 repair from failed examples, variant {name}: {loop.RUN}, "
                      f"{'held-out' if loop.HELD_OUT else 'tuning'} split", "", *lines[:-2],
                      f"Failed examples by kind and good changes (2 is two or more; counted once "
                      f"per call of the step): {by}.", "", lines[-1]])  # fmt: skip
    Path(f"results/summaries/t80_repair_{name}{loop.TAG}.md").write_text(text + "\n")
    print(text)
