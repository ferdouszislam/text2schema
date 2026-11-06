"""Map a conceptual model (entities and relationships) to a contract, with a table policy.

Policies for a relationship:
  standard  a table only for M:N; a FK column on the "from" side otherwise
  model     a table for M:N and for relationships that the model marks as a record
  all       a table for every relationship
"""

from typing import Any

from t2s.model import Attribute, Contract, Inclusion, Key, NotNull

DTYPES = {"int", "text", "real", "date", "bool"}


def _dt(x: Any) -> str:
    return x if x in DTYPES else "text"


def _is_time(a: dict[str, Any]) -> bool:
    """Gold keys an event by its participants and its time (T36)."""
    n = str(a.get("name", "")).lower()
    return a.get("dtype") == "date" or "time" in n or "date" in n


def _key_type(e: dict[str, Any], k: str) -> str:
    return next((_dt(a.get("dtype")) for a in e.get("attributes", []) if a["name"] == k), "int")


def _ref_cols(to: str, key: list[str], role: str | None, taken: set[str]) -> list[str]:
    out = []
    for k in key:
        name = k if k.lower() != "id" else f"{to}_id"
        if role and not name.lower().startswith(role.lower()):
            name = f"{role}_{name}"
        while name in taken:
            name = f"{to}_{name}"
        out.append(name)
    return out


def to_contract(er: dict[str, Any], policy: str, time_key: bool = True) -> Contract:
    """Return the contract of the model under the policy. Bad parts are skipped."""
    ents = {e["name"]: e for e in er.get("entities", []) if e.get("name") and e.get("key")}
    attrs: list[Attribute] = []
    keys: list[Key] = []
    incs: list[Inclusion] = []
    nns: list[NotNull] = []
    cols: dict[str, set[str]] = {}

    def add(table: str, name: str, dtype: Any, required: bool) -> None:
        if name in cols.setdefault(table, set()):
            return
        cols[table].add(name)
        attrs.append(Attribute(table=table, name=name, dtype=_dt(dtype)))  # type: ignore[arg-type]
        if required:
            nns.append(NotNull(table=table, attr=name))

    for n, e in ents.items():
        for a in e.get("attributes", []):
            add(n, a["name"], a.get("dtype"), bool(a.get("required")) or a["name"] in e["key"])
        for k in e["key"]:
            add(n, k, "int", True)
        keys.append(Key(table=n, attrs=list(e["key"]), primary=True))
        keys += [Key(table=n, attrs=u, primary=False) for u in e.get("unique", [])
                 if u and set(u) <= cols[n]]  # fmt: skip
    for r in er.get("relationships", []):
        _relationship(r, ents, policy, add, cols, keys, incs, time_key)
    return Contract(attributes=attrs, keys=keys, inclusions=incs, not_nulls=nns, source="llm")


def _relationship(
    r: dict[str, Any],
    ents: dict[str, Any],
    policy: str,
    add: Any,
    cols: dict[str, set[str]],
    keys: list[Key],
    incs: list[Inclusion],
    time_key: bool,
) -> None:
    f, t = r.get("from"), r.get("to")
    if f not in ents or t not in ents:
        return
    card = r.get("cardinality", "N:1")
    table = card == "M:N" or policy == "all" or (policy == "model" and r.get("record"))
    fkey, tkey = ents[f]["key"], ents[t]["key"]
    if not table:
        refs = _ref_cols(t, tkey, r.get("role"), cols[f] if f != t else cols[f] | set(fkey))
        for c, k in zip(refs, tkey, strict=True):
            add(f, c, _key_type(ents[t], k), False)
        for a in r.get("attributes", []):
            add(f, a["name"], a.get("dtype"), False)
        incs.append(Inclusion(from_table=f, from_attrs=refs, to_table=t, to_attrs=list(tkey)))
        return
    name = r.get("name") or f"{f}_{t}"
    if name in ents:
        name = f"{name}_record"
    left = _ref_cols(f, fkey, None, set())
    right = _ref_cols(t, tkey, r.get("role") or (t if f == t else None), set(left))
    for c, k in zip(left, fkey, strict=True):
        add(name, c, _key_type(ents[f], k), True)
    for c, k in zip(right, tkey, strict=True):
        add(name, c, _key_type(ents[t], k), True)
    for a in r.get("attributes", []):
        add(name, a["name"], a.get("dtype"), False)
    when = [a["name"] for a in r.get("attributes", []) if time_key and _is_time(a)]
    pk = [*left, *right, *when] if card == "M:N" or when else left
    keys.append(Key(table=name, attrs=pk, primary=True))
    incs.append(Inclusion(from_table=name, from_attrs=left, to_table=f, to_attrs=list(fkey)))
    incs.append(Inclusion(from_table=name, from_attrs=right, to_table=t, to_attrs=list(tkey)))
