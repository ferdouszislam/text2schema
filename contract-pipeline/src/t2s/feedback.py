"""Render check violations as refinement feedback (brief section 4.8, ablation F1-F3).

F1: fail only. F1R (Q16): F1 plus the attempt number and a request for a different schema, so a
repeated answer does not repeat the prompt at temperature 0. F2: F1 plus the direction and the
constraint in plain words.
F3: F2 plus the counterexample instance as a small table per relation that the
constraint names.
"""

from typing import Literal

from t2s.model import FD, Constraint, Inclusion, Instance, Key, NotNull, Violation

Level = Literal["F1", "F1R", "F2", "F3"]
FAIL = "Verification failed."
NULL_TEXT = "NULL"


def _cols(attrs: list[str]) -> str:
    return "(" + ", ".join(attrs) + ")" if len(attrs) > 1 else attrs[0]


def rule(c: Constraint) -> str:
    """Return a constraint in plain words.

    Args:
        c: The constraint.

    Returns:
        One sentence without a final period.
    """
    match c:
        case Key(primary=True):
            return f"{_cols(c.attrs)} identifies one row of {c.table} and is never NULL"
        case Key():
            return f"no two rows of {c.table} have the same non-NULL value of {_cols(c.attrs)}"
        case FD():
            return f"in {c.table}, rows with the same {_cols(c.lhs)} have the same {_cols(c.rhs)}"
        case Inclusion():
            src = f"{c.from_table}.{_cols(c.from_attrs)}"
            return f"every non-NULL {src} value appears in {c.to_table}.{_cols(c.to_attrs)}"
        case NotNull():
            return f"{c.table}.{c.attr} is never NULL"


def tables_of(c: Constraint) -> list[str]:
    """Return the tables that a constraint names, in order, without repeats."""
    if isinstance(c, Inclusion):
        return list(dict.fromkeys([c.from_table, c.to_table]))
    return [c.table]


def explain(v: Violation) -> str:
    """Return one line that states the direction and the violated constraint."""
    if v.direction == "too_weak":
        return f"- Too weak: the schema allows data in which this rule fails: {rule(v.constraint)}."
    return (
        f"- Too strong: the schema enforces this rule, but the requirements allow data "
        f"in which it fails: {rule(v.constraint)}."
    )


def table_text(instance: Instance, table: str) -> str:
    """Return the rows of one relation as a text table. -1 prints as NULL.

    Args:
        instance: The counterexample instance.
        table: The relation name.

    Returns:
        A header line, a rule line, and one line per row.
    """
    rows = instance.rows.get(table, [])
    if not rows:
        return f"{table}: (no rows)"
    cols = list(rows[0])
    cells = [[NULL_TEXT if r[c] == -1 else str(r[c]) for c in cols] for r in rows]
    widths = [max(len(c), *(len(row[i]) for row in cells)) for i, c in enumerate(cols)]
    line = " | ".join(c.ljust(w) for c, w in zip(cols, widths, strict=True))
    sep = "-+-".join("-" * w for w in widths)
    body = [" | ".join(v.ljust(w) for v, w in zip(row, widths, strict=True)) for row in cells]
    return "\n".join(ln.rstrip() for ln in [f"{table}:", line, sep, *body])


def render(violations: list[Violation], level: Level, attempt: int = 1) -> str:
    """Render violations as feedback text for the LLM.

    Args:
        violations: The violations from the check.
        level: F1, F1R, F2, or F3.
        attempt: The number of the checked schema, from 1. Only F1R uses it.

    Returns:
        The feedback text.
    """
    if level == "F1":
        return FAIL
    if level == "F1R":
        return f"{FAIL}\nThis was attempt {attempt}. Write a schema that differs from this one."
    parts = [FAIL]
    for v in violations:
        parts.append(explain(v))
        if level == "F3":
            tables = "\n\n".join(table_text(v.instance, t) for t in tables_of(v.constraint))
            parts.append("  Example data:\n" + _indent(tables, "    "))
    return "\n".join(parts)


def _indent(text: str, pad: str) -> str:
    return "\n".join(pad + ln if ln else ln for ln in text.splitlines())
