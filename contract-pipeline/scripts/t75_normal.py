"""T75: Boyce-Codd normal form check from extracted dependencies; the algorithm decides; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t75_normal.py VARIANT
The step "normal" changes the stored contract of one item:
  1. One model call lists the functional dependencies inside the tables that do not start from
     the primary key (prompts/fds.txt). A dependency on a column that the table does not have,
     or with the primary key in its left side, is left out.
  2. No model: the dependencies of a table are the listed ones and key -> all columns for each
     key. X -> Y violates Boyce-Codd normal form when the closure of X is not the whole table.
     Each closure is computed two times: the textbook algorithm, and Z3 (X -> a follows from
     the dependencies exactly when "the dependencies hold and X -> a fails" has no model of
     two rows). The two results are compared.
  3. (variant normal_checked) Z3 gives two rows of the table that satisfy its keys and break
     the dependency. A judge model (gpt-oss-120b, medium; prompts/judge_v2.txt) reads the
     text and the two rows. The dependency counts only when the judge says FORBIDDEN.
  4. A table with a violation X -> Y is split: the columns that X determines go to a new table
     with the primary key X, and the old table keeps X as a foreign key. The split is lossless
     because X is a key of the new table; Z3 checks this too (X -> all columns of the new
     table). A split that moves a primary key column is not made.
The variants and the report are those of T72 (judged pass of the frozen rubric judge):
  normal          steps 1, 2 and 4
  normal_checked  steps 1 to 4
Also printed: tables, dependencies listed and kept, violations, splits, and the comparison of
the two closure computations.
"""

import sys
import threading
from collections import Counter
from pathlib import Path

import t72_loop as loop
import z3
from t30_compile_contract import ITEMS
from t50_audit_pack import show
from t59_coverage import CLIENT
from t74_disputes import ASK

from t2s.baselines.bernstein import closure
from t2s.compile import compile_contract
from t2s.errors import LLMError, LLMResponseError
from t2s.extract import parse_json
from t2s.feedback import table_text
from t2s.judge import verdict
from t2s.llm import load_prompt
from t2s.model import FD, Attribute, Contract, Inclusion, Instance, Key
from t2s.verify.encode import encode_fd, make_cells

VERSION, TEMPLATE = load_prompt(Path("prompts/fds.txt"))
JUDGE = load_prompt(Path("prompts/judge_v2.txt"))
STATS: Counter[str] = Counter()
Z3 = threading.Lock()  # the Z3 Python objects of two threads must not be freed at the same time


def listed(iid: str, c: Contract) -> list[FD]:
    """Return the dependencies that the model lists, on columns that the tables have."""
    prompt = TEMPLATE.format(description=ITEMS[iid].description,
                             tables="\n".join(show(compile_contract(c))))  # fmt: skip
    try:
        got = parse_json(CLIENT.complete(prompt, VERSION, "fds").content).get("fds", [])
    except (LLMError, LLMResponseError, ValueError):
        return []
    cols = {
        t: {a.name for a in c.attributes if a.table == t} for t in {a.table for a in c.attributes}
    }
    out = []
    for f in [f for f in got if isinstance(f, dict)]:
        t, lhs, rhs = str(f.get("table")), f.get("lhs") or [], f.get("rhs") or []
        pk = next((set(k.attrs) for k in c.keys if k.table == t and k.primary), set())
        rhs = [x for x in rhs if x not in lhs]
        STATS["dependencies listed"] += 1
        if t in cols and lhs and rhs and set(lhs) | set(rhs) <= cols[t] and not pk <= set(lhs):
            out.append(FD(table=t, lhs=lhs, rhs=rhs))
    STATS["dependencies kept"] += len(out)
    return out


def determined(table: str, cols: list[str], fds: list[FD], x: list[str]) -> set[str]:
    """Return the closure of X in the table, computed by the algorithm and checked with Z3."""
    pairs = [(frozenset(f.lhs), frozenset(f.rhs)) for f in fds]
    got = set(closure(frozenset(x), pairs)) & set(cols)
    with Z3:
        ctx = z3.Context()
        cells = make_cells([Attribute(table=table, name=a, dtype="int") for a in cols], 2, ctx)
        solver = z3.Solver(ctx=ctx)
        solver.add(*[encode_fd(f, cells, 2) for f in fds])
        for a in cols:
            solver.push()
            solver.add(z3.Not(encode_fd(FD(table=table, lhs=x, rhs=[a]), cells, 2)))
            STATS["closure queries"] += 1
            STATS["closure queries where Z3 and the algorithm agree"] += (
                solver.check() == z3.unsat) == (a in got)  # fmt: skip
            solver.pop()
    return got


def confirmed(iid: str, cols: list[str], known: list[FD], f: FD) -> bool:
    """Return True when the judge forbids two rows that keep the keys and break f."""
    with Z3:
        ctx = z3.Context()
        cells = make_cells([Attribute(table=f.table, name=a, dtype="int") for a in cols], 2, ctx)
        solver = z3.Solver(ctx=ctx)
        solver.add(*[encode_fd(k, cells, 2) for k in known], z3.Not(encode_fd(f, cells, 2)))
        solver.add(*[v >= 0 for col in cells.values() for v in col])
        ok = solver.check() == z3.sat
        m = solver.model() if ok else None
        rows = [{a: m.eval(cells[f"{f.table}.{a}"][i], model_completion=True).as_long()
                 for a in cols} for i in range(2)] if m else []  # fmt: skip
    if not rows:
        return False
    data = table_text(Instance(rows={f.table: rows}), f.table)
    prompt = JUDGE[1].format(description=ITEMS[iid].description, data=data)
    try:
        said = verdict(ASK.complete(prompt, JUDGE[0], "judge").content)
    except (LLMError, LLMResponseError):
        said = None
    STATS[f"judge says {said}"] += 1
    return said == "FORBIDDEN"


def split(c: Contract, f: FD, moved: set[str]) -> Contract:
    """Return the contract with the moved columns of the table of f in a new table, key f.lhs."""
    new = f"{f.table}_{'_'.join(f.lhs)}"
    attrs = [a.model_copy(update={"table": new}) if a.table == f.table and a.name in moved else a
             for a in c.attributes]  # fmt: skip
    attrs += [a.model_copy(update={"table": new}) for a in c.attributes
              if a.table == f.table and a.name in f.lhs]  # fmt: skip
    gone = lambda t, xs: t == f.table and bool(set(xs) & moved)  # noqa: E731
    keys = [k for k in c.keys if not gone(k.table, k.attrs)]
    keys.append(Key(table=new, attrs=f.lhs, primary=True))
    incs = [i.model_copy(update={"from_table": new}) if gone(i.from_table, i.from_attrs)
            and set(i.from_attrs) <= moved else i for i in c.inclusions]  # fmt: skip
    incs = [
        i for i in incs if not gone(i.from_table, i.from_attrs) and not gone(i.to_table, i.to_attrs)
    ]
    incs.append(Inclusion(from_table=f.table, from_attrs=f.lhs, to_table=new, to_attrs=f.lhs))
    nns = [n.model_copy(update={"table": new}) if gone(n.table, [n.attr]) else n
           for n in c.not_nulls]  # fmt: skip
    return c.model_copy(update={"attributes": attrs, "keys": keys, "inclusions": incs,
                                "not_nulls": nns, "fds": []})  # fmt: skip


def normal(iid: str, c: Contract, ask: bool = False) -> Contract:
    """Return the contract with each table that violates Boyce-Codd normal form split.

    Args:
        iid: The item.
        c: The contract.
        ask: True splits only for a dependency that the judge confirms.
    """
    STATS["tables"] += len({a.table for a in c.attributes})
    for f in listed(iid, c):
        cols = [a.name for a in c.attributes if a.table == f.table]
        if not set(f.lhs) | set(f.rhs) <= set(cols):  # an earlier split moved the columns
            continue
        known = [FD(table=f.table, lhs=k.attrs, rhs=cols) for k in c.keys if k.table == f.table]
        got = determined(f.table, cols, [*known, f], f.lhs)
        if got == set(cols):
            continue
        STATS["violations"] += 1
        pk = next((set(k.attrs) for k in c.keys if k.table == f.table and k.primary), set())
        moved = got - set(f.lhs)
        if ask and not confirmed(iid, cols, known, f):
            continue
        if moved & pk or any(a.table == f"{f.table}_{'_'.join(f.lhs)}" for a in c.attributes):
            continue
        c = split(c, f, moved)
        new = [a.name for a in c.attributes if a.table == f"{f.table}_{'_'.join(f.lhs)}"]
        lossless = determined("new", new, [FD(table="new", lhs=f.lhs, rhs=new)], f.lhs) == set(new)
        STATS["splits"] += 1
        STATS["splits that Z3 shows lossless"] += lossless
    return c


loop.STEPS["normal"] = normal
loop.STEPS["normal_checked"] = lambda i, c: normal(i, c, True)
loop.VARIANTS["normal"] = ("normal",)
loop.VARIANTS["normal_checked"] = ("normal_checked",)

if __name__ == "__main__":
    name = sys.argv[1]
    lines = loop.main(name, None)
    stats = "; ".join(f"{k} {n}" for k, n in STATS.items())
    text = "\n".join([f"# T75 normal-form check from dependencies ({VERSION}), variant {name}: "
                      f"{loop.RUN}, tuning split", "", *lines[:-2],
                      f"Counts (once per call of the step): {stats}.", "", lines[-1]])  # fmt: skip
    Path(f"results/summaries/t75_normal_{name}.md").write_text(text + "\n")
    print(text)
