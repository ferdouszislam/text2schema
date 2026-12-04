"""Compile a contract to a schema (configuration C5, T30).

The contract tables become the schema tables. A key becomes PRIMARY KEY (the first primary
key of the table) or UNIQUE. An FD whose two sides cover a primary key makes its left side a key
and becomes UNIQUE; other FDs cannot be stated in SQL and are left out. (Before T87, an FD whose
two sides covered the table also became UNIQUE. That is not sound when rows can repeat: Lean
proof in lean/T2S/Proofs.lean. On the 11915 stored contracts the two rules give the same DDL.)
An inclusion becomes a FOREIGN KEY when its target is a key, because SQLite needs a key there.
A not-null becomes NOT NULL. The two-sided check of the result against the contract
(translation validation) then reports exactly the rules that the DDL does not state.
"""

from t2s.model import Contract, Key, Schema, Table


def _is_key(lhs_rhs: set[str], keys: list[Key]) -> bool:
    """Return True when an FD lhs -> rhs makes lhs a key: lhs and rhs cover a primary key."""
    return any(k.primary and set(k.attrs) <= lhs_rhs for k in keys)


def _table(c: Contract, name: str) -> Table:
    attrs = [a for a in c.attributes if a.table == name]
    cols = {a.name for a in attrs}
    keys = [k for k in c.keys if k.table == name and set(k.attrs) <= cols]
    keys += [Key(table=name, attrs=f.lhs, primary=False) for f in c.fds
             if f.table == name and _is_key(set(f.lhs) | set(f.rhs), keys)]  # fmt: skip
    seen: list[set[str]] = []
    out: list[Key] = []
    for k in sorted(keys, key=lambda k: not k.primary):
        if set(k.attrs) in seen:
            continue
        seen.append(set(k.attrs))
        out.append(k.model_copy(update={"primary": k.primary and not any(o.primary for o in out)}))
    nns = [n for n in c.not_nulls if n.table == name and n.attr in cols]
    return Table(name=name, attributes=attrs, keys=out, not_nulls=nns)


def compile_contract(c: Contract) -> Schema:
    """Return the schema that states the contract as far as SQL can.

    Args:
        c: The contract.

    Returns:
        One table per contract table, in the order of first use.
    """
    tables = {n: _table(c, n) for n in dict.fromkeys(a.table for a in c.attributes)}
    for i in c.inclusions:
        src, dst = tables.get(i.from_table), tables.get(i.to_table)
        if src and dst and any(set(k.attrs) == set(i.to_attrs) for k in dst.keys):
            src.inclusions = [*src.inclusions, i]
    return Schema(tables=list(tables.values()))
