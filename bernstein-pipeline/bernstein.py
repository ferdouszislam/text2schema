"""Bernstein's 3NF synthesis (Bernstein, 1976) of extracted attributes and FDs.

Steps: (1) compute a minimal cover, (2) make one relation per left side with all its right
sides, (3) add a relation that holds a key of the universal relation when no relation holds
one, (4) drop a relation whose attributes are a subset of another relation. Each relation's
left side is its primary key. A relation that holds the key of another relation gets a
foreign key to it.

Ported from text2schema (src/t2s/baselines/bernstein.py, Tanzim Hossain Romel) with no change
to the algorithm; names here are plain attribute names.
"""

from itertools import combinations
import json
import re


_FD = re.compile(r"^\s*\[([^\]]*)\]\s*->\s*\[([^\]]*)\]\s*$")
_REL = re.compile(r"^\s*(\w+)\s*\((.*)\)\s*$")
_TYPE_WORD = re.compile(r"\s*([A-Za-z][A-Za-z0-9]*(?:\s+[A-Za-z][A-Za-z0-9]*)*)")
# SQL type name -> SQLite storage type; any other name is TEXT. Dates are TEXT, booleans INTEGER.
_INTEGER = {"INT", "INTEGER", "BIGINT", "SMALLINT", "TINYINT", "MEDIUMINT", "INT2", "INT8",
            "UNSIGNED BIG INT", "SERIAL", "BIGSERIAL", "BOOLEAN", "BOOL", "BIT"}
_REAL = {"FLOAT", "DOUBLE", "DOUBLE PRECISION", "DECIMAL", "DEC", "NUMERIC", "REAL", "MONEY"}


def sqlite_type(declared):
    """Return INTEGER, REAL or TEXT for a declared SQL type such as VARCHAR(255)."""
    m = _TYPE_WORD.match(str(declared))
    base = " ".join(m[1].upper().split()) if m else ""
    return "INTEGER" if base in _INTEGER else "REAL" if base in _REAL else "TEXT"


def closure(attrs, fds):
    """Return the closure of a set of attributes under a list of (lhs, rhs) frozensets."""
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs <= result and not rhs <= result:
                result |= rhs
                changed = True
    return frozenset(result)


def minimal_cover(fds):
    """Return a minimal cover in a deterministic order (FDs sorted by their attributes)."""
    split = sorted({(lhs, frozenset([a])) for lhs, rhs in fds for a in rhs if a not in lhs},
                   key=lambda f: (sorted(f[0]), sorted(f[1])))
    reduced = []
    for lhs, rhs in split:
        left = set(lhs)
        for a in sorted(lhs):
            if len(left) > 1 and rhs <= closure(frozenset(left - {a}), split):
                left.discard(a)
        reduced.append((frozenset(left), rhs))
    reduced = list(dict.fromkeys(reduced))
    out = list(reduced)
    for fd in reduced:
        rest = [f for f in out if f != fd]
        if fd[1] <= closure(fd[0], rest):
            out = rest
    return out


def candidate_key(universe, fds):
    """Return the smallest candidate key in sorted order; attributes on no right side are in it."""
    core = universe - frozenset().union(*(rhs for _, rhs in fds))
    rest = sorted(universe - core)
    for size in range(len(rest) + 1):
        for combo in combinations(rest, size):
            if closure(core | frozenset(combo), fds) == universe:
                return core | frozenset(combo)
    return universe


def relations(universe, fds):
    """Return the synthesized relations as (attributes, key) pairs, in a deterministic order."""
    groups = {}
    for lhs, rhs in minimal_cover(fds):
        groups.setdefault(lhs, set(lhs)).update(rhs)
    rels = [(frozenset(attrs), lhs) for lhs, attrs in groups.items()]
    if not any(closure(key, fds) == universe for _, key in rels):
        key = candidate_key(universe, fds)
        rels.append((key, key))
    rels = [r for r in rels if not any(r[0] < o[0] for o in rels)]
    rels = list({r[0]: r for r in rels}.values())
    return sorted(rels, key=lambda r: (sorted(r[1]), sorted(r[0])))


def key_names(relational_schema):
    """Return the table name of each primary key in a relational schema (first one wins)."""
    out = {}
    for line in (relational_schema or "").splitlines():
        m = _REL.match(line)
        if m:
            key = re.findall(r"<u>\s*(\w+)\s*</u>", m[2])
            out.setdefault(frozenset(key), m[1])
    return out


def synthesize(attribute_types, fds, names=None):
    """Return the tables of a 3NF schema: dicts with name, columns, types, key, foreign_keys.

    attribute_types maps each attribute to its declared SQL type, in the extraction's order.
    fds is a list of (lhs, rhs) frozensets of attribute names. A relation takes the name in
    names of its key (the first proposal's table with that primary key), else R<n>_<key>.
    """
    rels = relations(frozenset(attribute_types), fds)
    tnames = [(names or {}).get(key, f"R{i + 1}_" + "_".join(sorted(key)))
              for i, (_, key) in enumerate(rels)]
    # A model can give two keys one name (9b: four tables named Answer_Map); number repeats.
    tnames = [n if tnames[:i].count(n) == 0 else f"{n}_{tnames[:i].count(n) + 1}"
              for i, n in enumerate(tnames)]
    tables = []
    for i, (attrs, key) in enumerate(rels):
        cols = sorted(attrs, key=lambda a: (a not in key, a))
        fks = [(sorted(okey), tnames[j]) for j, (_, okey) in enumerate(rels)
               if j != i and okey <= attrs and okey != key]
        tables.append({"name": tnames[i], "columns": cols,
                       "types": {c: sqlite_type(attribute_types[c]) for c in cols},
                       "key": sorted(key), "foreign_keys": fks})
    return tables


def from_extraction(attribute_types_json, fds_json, relational_schema=None):
    """Return the tables for one extraction row, or None when it gives no attributes.

    FDs that name an attribute the extraction did not list are left out.
    """
    try:
        types = json.loads(attribute_types_json or "{}")
        deps = json.loads(fds_json or "[]")
    except ValueError:
        return None
    if not isinstance(types, dict) or not types:
        return None
    fds = []
    for d in deps:
        m = _FD.match(str(d))
        if m:
            lhs = [x.strip() for x in m[1].split(",") if x.strip()]
            rhs = [x.strip() for x in m[2].split(",") if x.strip()]
            if set(lhs) | set(rhs) <= set(types):
                fds.append((frozenset(lhs), frozenset(rhs)))
    return synthesize(types, fds, key_names(relational_schema))


def relational_text(tables):
    """Return the schema in the pipeline's format: Name(<u>Key</u>, Other), one per line."""
    return "\n".join(t["name"] + "(" + ", ".join(f"<u>{c}</u>" if c in t["key"] else c
                                                  for c in t["columns"]) + ")" for t in tables)


def _q(name):
    return '"' + name.replace('"', '""') + '"'


def create_queries(tables):
    """Return one SQLite CREATE TABLE statement per table, with its primary and foreign keys."""
    out = []
    for t in tables:
        lines = [f"  {_q(c)} {t['types'][c]}" for c in t["columns"]]
        lines.append(f"  PRIMARY KEY ({', '.join(map(_q, t['key']))})")
        for cols, target in t["foreign_keys"]:
            refs = ", ".join(map(_q, cols))
            lines.append(f"  FOREIGN KEY ({refs}) REFERENCES {_q(target)} ({refs})")
        out.append(f"CREATE TABLE {_q(t['name'])} (\n" + ",\n".join(lines) + "\n);")
    return out
