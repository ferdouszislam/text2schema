"""Requirement check (T69): a schema metric that needs the requirements text, not a gold schema.

A checklist states what the text requires, one fact per entry (prompts/requirements.txt). A
second step gives, for each entry, the tables and columns of the schema that store it
(prompts/locate.txt). This module is the third step. It has no LLM call: it reads the entries
and the locations, and decides each entry from the keys and foreign keys of the schema.

  thing  never fails: it only tells which table holds the thing; a thing that is not
         stored shows as fields and relations that are not stored
  field  the location names a column of the schema
  one, many, link  the two things are related. When the schema has a table for each, the
         tables are joined by a foreign key (direct, through a table that refers to both, or
         a chain of two keys), or a located column is in a foreign key. When not, the
         location names a column. The stated
         number (one or many) is not checked: the checklist model is not reliable on it.
  key    never fails. A stated uniqueness rule permits a key (see limits).

limits() lists the candidates of rule R2 of the audit rubric: a key made only of foreign
keys to two or more tables, on a table with other data, allows one row for each pair. A line
with a quantity and a rule that a "key" entry states are not candidates. The caller asks a
judge if the text needs more rows for a pair (prompts/repeat.txt). An item passes when no
entry fails and no key limits. Grounding is the share of the data
columns (not in a key, not in a foreign key) that a satisfied entry uses.
"""

from typing import Any

from t2s.eval.semantic import _gen_links
from t2s.model import Schema, Table

KINDS = ("thing", "field", "one", "link", "many", "key")
Req = dict[str, Any]
Where = dict[str, list[str]]
_LINE = ("quantity", "amount", "count", "qty")


def describe(r: Req) -> str:
    """Return one sentence for a checklist entry."""
    t, to = r.get("thing", "?"), r.get("to", "?")
    again = " The same pair can occur more than once." if r.get("repeat") else ""
    return {
        "thing": f"Store {t}.",
        "field": f"{t} has the field {r.get('field', '?')}.",
        "one": f"Each {t} has one {to}.",
        "link": f"{t} and {to} are related.",
        "many": f"One {t} can have many {to}, and one {to} many {t}.{again}",
        "key": f"{', '.join(map(str, r.get('fields', [])))} identify one {t} (unique).",
    }[r["kind"]]


def dedupe(reqs: list[Req]) -> list[Req]:
    """Return the entries without repeats: one entry for each field and each pair of things.

    Args:
        reqs: The checklist entries, in the order of the checklist.

    Returns:
        The entries, without a field that an earlier entry names for the same thing, and
        without a relation between two things that an earlier relation entry names.
    """
    seen: set[object] = set()
    out = []
    for r in reqs:
        thing = str(r.get("thing", "")).lower()
        key: object = None
        if r["kind"] == "field":
            key = (thing, str(r.get("field", "")).lower())
        elif r["kind"] in ("one", "many", "link"):
            key = frozenset((thing, str(r.get("to", "")).lower()))
        if key is None or key not in seen:
            out.append(r)
        seen.add(key)
    return out


class _Index:
    """Case-free lookup of the tables and columns that locations name."""

    def __init__(self, s: Schema) -> None:
        self.tables = {t.name.lower(): t for t in s.tables}

    def table(self, ref: str) -> Table | None:
        return self.tables.get(ref.split(".")[0].strip().lower())

    def col(self, ref: str) -> str | None:
        """Return the schema name of the column that ref names, or None."""
        t, _, c = ref.partition(".")
        table = self.table(t)
        names = {a.name.lower(): a.name for a in table.attributes} if table else {}
        return names.get(c.strip().lower())

    def cols(self, refs: list[str]) -> tuple[Table, set[str]] | None:
        """Return the one table of the refs and their columns; None when that fails."""
        tables = {id(t): t for r in refs if (t := self.table(r))}
        got = [self.col(r) for r in refs]
        if len(tables) != 1 or not refs or None in got:
            return None
        return next(iter(tables.values())), {c for c in got if c}


def _fk(t: Table, to: Table | None = None) -> set[str]:
    return {a for i in t.inclusions if to is None or i.to_table == to.name for a in i.from_attrs}


def _related(ix: _Index, w: Where, homes: bool) -> str:
    """Check a relation entry: located columns, with a foreign key when both have tables."""
    cols = [(t, c) for x in [*w.get("at", []), *w.get("to", [])]
            if (t := ix.table(x)) and (c := ix.col(x))]  # fmt: skip
    if not cols:
        return "not stored"
    return "" if not homes or any(c in _fk(t) for t, c in cols) else "stored without a foreign key"


def limits(reqs: list[Req], where: list[Where], s: Schema) -> list[str]:
    """Return the tables with a key that allows only one row for a pair of records.

    Args:
        reqs: The checklist entries.
        where: The location of each entry.
        s: The schema.

    Returns:
        The names of the tables with a key made only of foreign keys to two or more tables,
        with other columns and no quantity column, that no "key" entry of the checklist states.
    """
    ix = _Index(s)
    stated = [got for r, w in zip(reqs, where, strict=True) if r["kind"] == "key"
              and (got := ix.cols(w.get("at", [])))]  # fmt: skip
    out = []
    for t in s.tables:
        line = any(q in a.name.lower() for a in t.attributes for q in _LINE)
        for k in t.keys:
            key = set(k.attrs)
            targets = {i.to_table for i in t.inclusions if set(i.from_attrs) & key}
            ok = any(u is t and key <= cols for u, cols in stated)
            if (key <= _fk(t) and len(targets) > 1 and len(t.attributes) > len(key)
                    and not line and not ok):  # fmt: skip
                out.append(t.name)
    return out


def check(reqs: list[Req], where: list[Where], s: Schema) -> list[str]:
    """Decide each checklist entry against the schema.

    Args:
        reqs: The checklist entries. Each has "kind" (one of KINDS) and "thing".
        where: The location of each entry: {"at": [...], "to": [...]} with Table or
            Table.column names.
        s: The schema.

    Returns:
        One string per entry: empty when the schema satisfies it, else the reason.
    """
    ix = _Index(s)
    home: dict[str, Table] = {}
    for r, w in zip(reqs, where, strict=True):
        at = w.get("at", [])
        if r["kind"] == "thing" and at and "." not in at[0] and (t := ix.table(at[0])):
            home[str(r["thing"]).lower()] = t
    out = []
    for r, w in zip(reqs, where, strict=True):
        kind, at = r["kind"], w.get("at", [])
        here, there = home.get(str(r["thing"]).lower()), home.get(str(r.get("to", "")).lower())
        if kind == "field":
            found = at and all(ix.col(x) or ("." not in x and ix.table(x)) for x in at)
            out.append("" if found else "not stored")
        elif kind in ("one", "many", "link"):
            if here is None or there is None:
                out.append(_related(ix, w, False))
            elif here is there or _gen_links(s, here.name, there.name) > 0:
                out.append("")
            else:
                out.append(_related(ix, w, True))
        else:
            out.append("")
    return out


def grounding(where: list[Where], verdicts: list[str], s: Schema) -> float:
    """Return the share of the data columns that a satisfied entry uses; 1.0 with none."""
    ix = _Index(s)
    used = {(t.name, c) for w, v in zip(where, verdicts, strict=True) if not v
            for x in [*w.get("at", []), *w.get("to", [])]
            if (t := ix.table(x)) and (c := ix.col(x))}  # fmt: skip
    data = {(t.name, a.name) for t in s.tables for a in t.attributes
            if a.name not in _fk(t) | {x for k in t.keys for x in k.attrs}}  # fmt: skip
    return len(data & used) / len(data) if data else 1.0
