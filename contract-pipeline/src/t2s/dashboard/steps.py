"""Data for the pipeline studio (studio.py): one function per thing that a page shows.

No Streamlit here, so the tests can call each function. The studio shows configuration C5:
requirements text -> contract (one LLM call) -> compiled SQL -> Z3 check -> score against
gold -> a grade by the user.
"""

import json
import time
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Any

from t2s.align import Embed, align, project_with_drops, restrict
from t2s.eval.metrics import contract_metrics
from t2s.gold import gold_contract
from t2s.model import (
    FD,
    Alignment,
    Attribute,
    CheckResult,
    Constraint,
    Contract,
    Inclusion,
    Instance,
    Key,
    NotNull,
    Schema,
    constraint_refs,
)
from t2s.verify.check import check_contracts
from t2s.verify.encode import encode_constraint, make_cells

LABELS = ("MISS", "WRONG", "CONV", "SCORER", "GOLD")
GRADES = Path("data/audit/studio_grades.jsonl")
EXAMPLE = ("A library has members and books. Each member has a card number, a name and a phone "
           "number. Each book has an ISBN, a title and an author. A member can borrow many books; "
           "each loan records the loan date and the return date.")  # fmt: skip
ASKS = {"too_weak": "Does the SQL enforce this contract rule?",
        "too_strong": "Does the contract allow this SQL rule?"}  # fmt: skip


def rule_text(c: Constraint) -> str:
    """Return one plain sentence for a rule."""
    if isinstance(c, Key):
        kind = "Primary key" if c.primary else "Key"
        return f"{kind}: no two rows of {c.table} have the same ({', '.join(c.attrs)})"
    if isinstance(c, Inclusion):
        return (f"Reference: each {c.from_table}({', '.join(c.from_attrs)}) exists in "
                f"{c.to_table}({', '.join(c.to_attrs)})")  # fmt: skip
    if isinstance(c, NotNull):
        return f"Not null: {c.table}.{c.attr} always has a value"
    return f"Dependency: in {c.table}, ({', '.join(c.lhs)}) decides ({', '.join(c.rhs)})"


def _same(a: Constraint, b: Constraint) -> bool:
    if isinstance(a, Key) and isinstance(b, Key):
        return a.table == b.table and set(a.attrs) == set(b.attrs)
    return a == b


def clause(c: Constraint, schema: Schema) -> str:
    """Return the SQL clause that states the rule in the compiled schema, or why there is none."""
    for s in schema.as_contract().constraints():
        if _same(c, s) or (isinstance(c, FD) and isinstance(s, Key) and c.table == s.table
                           and set(c.lhs) == set(s.attrs)):  # fmt: skip
            if isinstance(s, Key):
                return f"{'PRIMARY KEY' if s.primary else 'UNIQUE'} ({', '.join(s.attrs)})"
            if isinstance(s, Inclusion):
                return (f"FOREIGN KEY ({', '.join(s.from_attrs)}) REFERENCES "
                        f"{s.to_table}({', '.join(s.to_attrs)})")  # fmt: skip
            return f"{s.attr} NOT NULL" if isinstance(s, NotNull) else ""
    return "No SQL clause: SQL cannot state this rule"


@dataclass(frozen=True)
class Query:
    """One solver query: the rule that Z3 tries to break, and what it found."""

    direction: str
    rule: Constraint
    instance: Instance | None  # the counterexample; None means Z3 proved the rule


def queries(impl: Contract, spec: Contract, result: CheckResult) -> list[Query]:
    """Return every query of the two-sided check, in solver order, with its outcome."""
    out = []
    for direction, rules in (("too_weak", spec.constraints()), ("too_strong", impl.constraints())):
        for c in rules:
            hit = next((v for v in result.violations
                        if v.direction == direction and v.constraint == c), None)  # fmt: skip
            out.append(Query(direction, c, hit.instance if hit else None))
    return out


def smt(c: Constraint, k: int) -> str:
    """Return the Z3 formula of one rule over k rows per table."""
    attrs = [Attribute(table=q.split(".", 1)[0], name=q.split(".", 1)[1], dtype="int")
             for q in dict.fromkeys(constraint_refs(c))]  # fmt: skip
    return str(encode_constraint(c, make_cells(attrs, k), k))


def tables_of(c: Constraint) -> list[str]:
    """Return the tables that a rule names."""
    return [c.from_table, c.to_table] if isinstance(c, Inclusion) else [c.table]


def without(schema: Schema, c: Constraint) -> Schema:
    """Return the schema with one of its rules removed."""
    tables = [t.model_copy(update={"keys": [k for k in t.keys if k != c],
                                   "inclusions": [i for i in t.inclusions if i != c],
                                   "not_nulls": [n for n in t.not_nulls if n != c]})
              for t in schema.tables]  # fmt: skip
    return Schema(tables=tables)


@dataclass(frozen=True)
class Compare:
    """A generated schema against gold: the matcher result, the check, and the error units."""

    alignment: Alignment
    metrics: dict[str, Any]
    impl: Contract
    spec: Contract
    result: CheckResult
    units: list[str]


def compare(gen: Schema, gold: Schema, embed: Embed | None) -> Compare:
    """Score a schema against gold and list its error units (the T50 audit units)."""
    al = align(gen, gold, embed, content=True, v2=True)
    matched = {q.split(".")[0] for _, q in al.pairs}
    units = [f"T {t.name}({', '.join(a.name for a in t.attributes)})"
             for t in gold.tables if t.name not in matched]  # fmt: skip
    units += [f"C {q}" for q in al.missing if q.split(".")[0] in matched]
    spec, _ = project_with_drops(gold_contract(gold), al, gen)
    impl, _ = restrict(gen.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, 3, 10)
    for v in res.violations:
        if not isinstance(v.constraint, NotNull):
            side = "gold rule not enforced" if v.direction == "too_weak" else "rule gold forbids"
            units.append(f"R {side}: {rule_text(v.constraint)}")
    return Compare(al, contract_metrics(gen, gold, al, 3, 10), impl, spec, res, units)


def diagram(s: Schema) -> str:
    """Return a Graphviz diagram: one box per table, one arrow per foreign key."""
    out = ['digraph { rankdir=LR; bgcolor="transparent"; node [shape=plain fontname="Helvetica" '
           'fontsize=11]; edge [color="#888888" arrowsize=0.7];']  # fmt: skip
    for t in s.tables:
        pk = {a for k in t.keys if k.primary for a in k.attrs}
        rows = "".join(
            f'<tr><td align="left">{"<b>" + escape(a.name) + "</b> (PK)" if a.name in pk
                                     else escape(a.name)}</td>'
            f'<td align="left"><font color="#777777">{a.dtype}</font></td></tr>'
            for a in t.attributes)  # fmt: skip
        out.append(f'"{t.name}" [label=<<table border="0" cellborder="1" cellspacing="0" '
                   f'cellpadding="4" bgcolor="white"><tr><td colspan="2" bgcolor="#e8eef7">'
                   f'<b>{escape(t.name)}</b></td></tr>{rows}</table>>];')  # fmt: skip
        out += [f'"{t.name}" -> "{i.to_table}" [label="{", ".join(i.from_attrs)}" fontsize=9 '
                f'fontcolor="#888888"];' for i in t.inclusions]  # fmt: skip
    return "\n".join([*out, "}"])


def verdict(labels: list[str]) -> str:
    """Return the rubric verdict of an item from its unit labels."""
    if any(lab not in LABELS for lab in labels):
        return "not graded"
    bad = sum(lab in ("MISS", "WRONG") for lab in labels)
    return "correct" if bad == 0 else "one model error" if bad == 1 else "model errors"


def load_grades(path: Path = GRADES) -> dict[str, dict[str, Any]]:
    """Return the last saved grade per key (run and item)."""
    if not path.exists():
        return {}
    rows = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    return {r["key"]: r for r in rows}


def save_grade(key: str, grade: dict[str, Any], path: Path = GRADES) -> None:
    """Append one grade. The last line for a key is the grade in force."""
    path.parent.mkdir(parents=True, exist_ok=True)
    row = {"key": key, **grade, "time": time.strftime("%Y-%m-%dT%H:%M:%S")}
    with path.open("a") as f:
        f.write(json.dumps(row) + "\n")
