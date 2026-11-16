"""T73: what does the Z3 two-sided check detect? Fault injection on compiled schemas; no LLM.

Run: PYTHONPATH=scripts uv run python scripts/t73_mutation.py
The reference is the compiled schema of each stored C5-GEPA contract (tuning split). A mutant
is the reference with one change, at one random site per operator and item (seed 73):
  faults    drop_key, pk_to_unique, key_add_col, key_drop_col, drop_fk, fk_retarget, drop_nn,
            add_nn, add_unique: a compiler fault or a wrong hand edit of the DDL
  rewrites  reorder (tables, columns and rules in another order), nn_on_pk (NOT NULL on a
            primary key column), unique_on_pk, unique_superset (UNIQUE on the primary key and
            one more column): the DDL text changes, the accepted databases do not
A key that a foreign key refers to is not changed, and a mutant that SQLite cannot build is
left out. Three detectors compare the mutant with the reference:
  z3    the two-sided check at k = 3 rows reports a violation
  sets  the sets of columns and rules differ
  text  the DDL text differs
Two tests with SQLite, which is independent of the Z3 encoding:
  confirmed  mutants with a Z3 alarm for which SQLite accepts one of the Z3 instances under
             one schema and rejects it under the other
  refuted    mutants with no Z3 alarm for which one of 300 random small databases (the changed
             table and the tables it refers to, 1 to 3 rows, values NULL, 0, 1) is accepted
             under one schema and rejected under the other
Known cause of the refuted pk_to_unique mutants: SQLite gives a new number to a NULL in a
one-column INTEGER PRIMARY KEY, also with NOT NULL, so it accepts a row that the Z3 model of a
primary key (and standard SQL) rejects. This is a gap between the model and SQLite, not a
fault that the check missed in the schema rules.
"""

import random
from collections import Counter
from collections.abc import Callable
from pathlib import Path

from t58_conventions import contracts

from t2s.compile import compile_contract
from t2s.ddl import to_ddl
from t2s.eval.sqlite_check import accepts, ddl_error
from t2s.model import Inclusion, Instance, Key, NotNull, Schema, Table
from t2s.verify.check import check
from t2s.verify.encode import NULL

RUN, SEED, K, TRIES = "final-c5-gepa", 73, 3, 300
Edit = Callable[[Schema, Table, random.Random], Table | None]


def _free_keys(s: Schema, t: Table) -> list[Key]:
    """Return the keys of the table that no foreign key refers to."""
    used = {tuple(i.to_attrs) for u in s.tables for i in u.inclusions if i.to_table == t.name}
    return [k for k in t.keys if tuple(k.attrs) not in used]


def _key(s: Schema, t: Table, r: random.Random, new: Callable[[Key], Key | None]) -> Table | None:
    """Return the table with one free key replaced by new(key); None when no key fits."""
    for k in r.sample(_free_keys(s, t), len(_free_keys(s, t))):
        got = new(k)
        if got is not None and got != k:
            keys = [got if x is k else x for x in t.keys if x is not k or got.attrs]
            return t.model_copy(update={"keys": keys})
    return None


def _others(t: Table, k: Key) -> list[str]:
    return [a.name for a in t.attributes if a.name not in k.attrs]


def key_add_col(s: Schema, t: Table, r: random.Random) -> Table | None:
    return _key(s, t, r, lambda k: k.model_copy(update={"attrs": [*k.attrs, r.choice(o)]})
                if (o := _others(t, k)) else None)  # fmt: skip


def fk_retarget(s: Schema, t: Table, r: random.Random) -> Table | None:
    pks = [k for u in s.tables for k in u.keys if k.primary and len(k.attrs) == 1]
    one = [i for i in t.inclusions if len(i.from_attrs) == 1]
    if not one:
        return None
    i = r.choice(one)
    to = [k for k in pks if k.table not in (i.to_table, t.name)]
    if not to:
        return None
    k = r.choice(to)
    new = Inclusion(from_table=t.name, from_attrs=i.from_attrs, to_table=k.table, to_attrs=k.attrs)
    return t.model_copy(update={"inclusions": [new if x is i else x for x in t.inclusions]})


def _nn(t: Table, r: random.Random, pk: bool) -> Table | None:
    """Return the table with NOT NULL on one more column, of the primary key or not."""
    have = {n.attr for n in t.not_nulls}
    key = {a for k in t.keys if k.primary for a in k.attrs}
    cols = [a.name for a in t.attributes if a.name not in have and (a.name in key) == pk]
    add = [NotNull(table=t.name, attr=r.choice(cols))] if cols else []
    return t.model_copy(update={"not_nulls": [*t.not_nulls, *add]}) if add else None


def _unique(t: Table, r: random.Random, kind: str) -> Table | None:
    """Return the table with one more UNIQUE rule: a data column, the primary key, or more."""
    pk = next((k.attrs for k in t.keys if k.primary), None)
    data = [a.name for a in t.attributes if not any(a.name in k.attrs for k in t.keys)]
    if kind == "data":
        attrs = [r.choice(data)] if data else None
    else:
        more = [r.choice(data)] if kind == "superset" and data else []
        attrs = [*pk, *more] if pk and (more or kind == "pk") else None
    if attrs is None or any(set(k.attrs) == set(attrs) and not k.primary for k in t.keys):
        return None
    return t.model_copy(update={"keys": [*t.keys, Key(table=t.name, attrs=attrs, primary=False)]})


def _drop(t: Table, r: random.Random, field: str) -> Table | None:
    old = list(getattr(t, field))
    return t.model_copy(update={field: r.sample(old, len(old) - 1)}) if old else None


def reorder(s: Schema, t: Table, r: random.Random) -> Table | None:
    mix = {f: r.sample(getattr(t, f), len(getattr(t, f)))
           for f in ("attributes", "keys", "inclusions", "not_nulls")}  # fmt: skip
    return t.model_copy(update=mix)


FAULTS: dict[str, Edit] = {
    "drop_key": lambda s, t, r: _key(s, t, r, lambda k: k.model_copy(update={"attrs": []})),
    "pk_to_unique": lambda s, t, r: _key(
        s, t, r, lambda k: k.model_copy(update={"primary": False}) if k.primary else None),
    "key_add_col": key_add_col,
    "key_drop_col": lambda s, t, r: _key(
        s, t, r, lambda k: k.model_copy(update={"attrs": k.attrs[1:]}) if k.attrs[1:] else None),
    "drop_fk": lambda s, t, r: _drop(t, r, "inclusions"),
    "fk_retarget": fk_retarget,
    "drop_nn": lambda s, t, r: _drop(t, r, "not_nulls"),
    "add_nn": lambda s, t, r: _nn(t, r, False),
    "add_unique": lambda s, t, r: _unique(t, r, "data"),
}  # fmt: skip
REWRITES: dict[str, Edit] = {
    "reorder": reorder,
    "nn_on_pk": lambda s, t, r: _nn(t, r, True),
    "unique_on_pk": lambda s, t, r: _unique(t, r, "pk"),
    "unique_superset": lambda s, t, r: _unique(t, r, "superset"),
}


def mutant(s: Schema, edit: Edit, r: random.Random) -> tuple[Schema, str] | None:
    """Return the schema with the edit on the first table (random order) that takes it."""
    for t in r.sample(s.tables, len(s.tables)):
        new = edit(s, t, r)
        if new is not None and new != t:
            m = Schema(tables=[new if x is t else x for x in s.tables])
            return (m, t.name) if ddl_error(m) is None else None
    return None


def _sets(s: Schema) -> set[str]:
    return {x.model_dump_json() for x in [*s.attributes(), *s.as_contract().constraints()]}


def _differs(a: Schema, b: Schema, inst: Instance) -> bool:
    return accepts(a, inst) != accepts(b, inst)


def _random(s: Schema, m: Schema, table: str, r: random.Random) -> Instance:
    """Return a random small database over the changed table and the tables it refers to."""
    by = {t.name: t for t in [*s.tables, *m.tables]}
    near = {table} | {i.to_table for x in (s, m) for t in x.tables if t.name == table
                      for i in t.inclusions}  # fmt: skip
    return Instance(rows={n: [{a.name: r.choice((NULL, 0, 1)) for a in by[n].attributes}
                              for _ in range(r.randint(1, K))] for n in sorted(near)})  # fmt: skip


def judge(s: Schema, m: Schema, table: str, r: random.Random) -> Counter[str]:
    """Return the detector results and the SQLite test of one mutant."""
    res = check(m, s.as_contract(), K)
    c = Counter(mutants=1, z3=not res.passed, sets=_sets(s) != _sets(m),
                text=to_ddl(s) != to_ddl(m), timeouts=res.timeouts)  # fmt: skip
    if res.violations:
        c["confirmed"] = any(_differs(s, m, v.instance) for v in res.violations)
    elif res.passed:
        c["refuted"] = any(_differs(s, m, _random(s, m, table, r)) for _ in range(TRIES))
    return c


def main() -> list[str]:
    r = random.Random(SEED)
    schemas = [compile_contract(c) for c in contracts(RUN).values() if c and c.attributes]
    lines = ["| kind | operator | mutants | z3 alarm | sets alarm | text alarm | z3 alarms "
             "confirmed by SQLite | no z3 alarm, refuted by SQLite | timeouts |",
             "|---|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for kind, ops in (("fault", FAULTS), ("rewrite", REWRITES)):
        total: Counter[str] = Counter()
        for name, edit in ops.items():
            c: Counter[str] = Counter()
            for s in schemas:
                got = mutant(s, edit, r)
                c += judge(s, got[0], got[1], r) if got else Counter()
            total += c
            lines.append(_row(kind, name, c))
        lines.append(_row(kind, "all", total))
    return lines


def _row(kind: str, name: str, c: Counter[str]) -> str:
    n = c["mutants"]
    return (f"| {kind} | {name} | {n} | {c['z3']} | {c['sets']} | {c['text']} | "
            f"{c['confirmed']} of {c['z3']} | {c['refuted']} of {n - c['z3']} | "
            f"{c['timeouts']} |")  # fmt: skip


if __name__ == "__main__":
    text = "\n".join([f"# T73 fault injection on the compile check: {RUN}, tuning split, "
                      f"k = {K}, seed {SEED}", "", *main(), ""])  # fmt: skip
    Path("results/summaries/t73_mutation.md").write_text(text)
    print(text)
