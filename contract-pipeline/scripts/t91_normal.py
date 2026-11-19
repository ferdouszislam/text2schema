"""T91: Z3-guided normal-form repair (src/t2s/normal.py) on the stored C5-GEPA contracts.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t91_normal.py VARIANT [test]
"test" runs the held-out split (run once, for the frozen variant); files then end in _test.
The step changes the contract of one item:
  1. One model call lists the FDs inside the tables that do not start from the primary key.
     It is the call of T75 (prompts/fds.txt, the same filter), so tuning answers are cached.
  2. (variant nf_checked) An FD counts only when the judge of T75 says FORBIDDEN to the two
     rows that Z3 builds: they keep the keys of the table and break the FD.
     (variant nf_named, no model call) An FD whose left side is foreign-key columns only is
     left out (it says the references are unique; that is a key, not a normal form). When the
     left side is one foreign-key column, a right column counts only when its name starts with
     the name of the referenced thing (customer_id -> customer_name: the column describes the
     customer; user_id -> feedback_content does not).
  3. normal.repair: the check finds each table that is not in BCNF or 3NF; Z3 moves the
     columns (to the table that the left side references, else to a new table) until the check
     finds no violation, BCNF first, then 3NF. Contracts in BCNF stay as they are.
The variants and the report are those of T72 (judged pass of the frozen rubric judge, paired
McNemar test against base). Also printed: the counts of normal.repair, summed over items.
"""

import sys
import threading
from collections import Counter
from pathlib import Path

import t72_loop as loop
import t75_normal as t75

from t2s.model import FD, Contract
from t2s.normal import repair

STATS: Counter[str] = Counter()
_LOCK = threading.Lock()


def named(c: Contract, f: FD) -> FD | None:
    """Return f with the right columns that describe what its left side references (nf_named)."""
    refs = {(i.from_attrs[0], i.to_table) for i in c.inclusions
            if i.from_table == f.table and len(i.from_attrs) == 1}  # fmt: skip
    fk = {x for x, _ in refs}
    if set(f.lhs) <= fk and len(f.lhs) > 1:
        return None
    if len(f.lhs) != 1 or f.lhs[0] not in fk:
        return f
    x = f.lhs[0]
    stems = {x.lower().removesuffix("_id")}
    stems |= {t.lower() for y, t in refs if y == x} | {
        t.lower().rstrip("s") for y, t in refs if y == x
    }
    rhs = [a for a in f.rhs if any(a.lower().startswith(f"{s}_") for s in stems)]
    return f.model_copy(update={"rhs": rhs}) if rhs else None


def step(iid: str, c: Contract, checked: bool = False, by_name: bool = False) -> Contract:
    """Return the contract after the Z3 normal-form repair under the model's FDs."""
    fds = t75.listed(iid, c)
    if by_name:
        fds = [g for f in fds if (g := named(c, f))]
    if checked:
        cols = {t: [a.name for a in c.attributes if a.table == t] for t in {f.table for f in fds}}
        known = {t: [FD(table=t, lhs=k.attrs, rhs=cols[t]) for k in c.keys if k.table == t]
                 for t in cols}  # fmt: skip
        fds = [f for f in fds if t75.confirmed(iid, cols[f.table], known[f.table], f)]
    new, info = repair(c, fds)
    with _LOCK:
        STATS["contracts"] += 1
        STATS["FDs from the model"] += len(fds)
        STATS.update(info)
    return new


loop.STEPS["nf"] = step
loop.STEPS["nf_checked"] = lambda i, c: step(i, c, True)
loop.VARIANTS["nf"] = ("nf",)
loop.VARIANTS["nf_checked"] = ("nf_checked",)
loop.STEPS["nf_named"] = lambda i, c: step(i, c, by_name=True)
loop.VARIANTS["nf_named"] = ("nf_named",)

if __name__ == "__main__":
    name = sys.argv[1]
    lines = loop.main(name, None)
    stats = "; ".join(f"{k} {n}" for k, n in STATS.items())
    split = "held-out" if loop.HELD_OUT else "tuning"
    title = f"# T91 Z3 normal-form repair, variant {name}: {loop.RUN}, {split} split"
    counts = f"Counts (summed over items): {stats}."
    text = "\n".join([title, "", *lines[:-2], counts, "", lines[-1]])
    Path(f"results/summaries/t91_normal_{name}{loop.TAG}.md").write_text(text + "\n")
    print(text)
