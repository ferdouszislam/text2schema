"""Bernstein 3NF synthesis (Bernstein, 1976), baseline C4 (brief section 4.10).

Steps: (1) compute a minimal cover, (2) make one relation per left side with all its right
sides, (3) add a relation that holds a key of the universal relation when no relation
holds one, (4) drop a relation whose attributes are a subset of another relation.
"""

from itertools import combinations

from t2s.model import Attribute, Contract, Inclusion, Key, Schema, Table

FDSet = list[tuple[frozenset[str], frozenset[str]]]


def closure(attrs: frozenset[str], fds: FDSet) -> frozenset[str]:
    """Return the closure of a set of attributes under a set of FDs."""
    result = set(attrs)
    changed = True
    while changed:
        changed = False
        for lhs, rhs in fds:
            if lhs <= result and not rhs <= result:
                result |= rhs
                changed = True
    return frozenset(result)


def minimal_cover(fds: FDSet) -> FDSet:
    """Return a minimal cover: single right sides, no extraneous left attributes, no redundant FD.

    The order is deterministic: FDs are sorted by their attributes.
    """
    split = sorted({(lhs, frozenset([a])) for lhs, rhs in fds for a in rhs if a not in lhs},
                   key=lambda f: (sorted(f[0]), sorted(f[1])))  # fmt: skip
    reduced: FDSet = []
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


def candidate_key(universe: frozenset[str], fds: FDSet) -> frozenset[str]:
    """Return one candidate key of the universal relation, the smallest in sorted order."""
    for size in range(1, len(universe) + 1):
        for combo in combinations(sorted(universe), size):
            if closure(frozenset(combo), fds) == universe:
                return frozenset(combo)
    return universe


def relations(universe: frozenset[str], fds: FDSet) -> list[tuple[frozenset[str], frozenset[str]]]:
    """Return the synthesized relations as (attributes, key) pairs.

    Args:
        universe: All attributes.
        fds: The FDs over the attributes.

    Returns:
        The relations in a deterministic order.
    """
    groups: dict[frozenset[str], set[str]] = {}
    for lhs, rhs in minimal_cover(fds):
        groups.setdefault(lhs, set(lhs)).update(rhs)
    rels = [(frozenset(attrs), lhs) for lhs, attrs in groups.items()]
    if not any(closure(key, fds) == universe for _, key in rels):
        key = candidate_key(universe, fds)
        rels.append((key, key))
    rels = [r for r in rels if not any(r[0] < o[0] for o in rels)]
    rels = list({r[0]: r for r in rels}.values())
    return sorted(rels, key=lambda r: (sorted(r[1]), sorted(r[0])))


def _column_names(qnames: list[str]) -> dict[str, str]:
    short = [q.split(".")[-1] for q in qnames]
    return {
        q: (n if short.count(n) == 1 else q.replace(".", "_"))
        for q, n in zip(qnames, short, strict=True)
    }


def _table_name(i: int, key: frozenset[str], names: dict[frozenset[str], str] | None) -> str:
    default = f"R{i + 1}_" + "_".join(q.split(".")[-1] for q in sorted(key))
    return (names or {}).get(key, default)


def synthesize(
    attributes: list[Attribute], fds: FDSet, names: dict[frozenset[str], str] | None = None
) -> Schema:
    """Synthesize a 3NF schema from attributes and FDs.

    Attribute names in fds are qualified names (table.attribute) from attributes. Each relation
    has its left side as the primary key. A relation that holds the key of another relation
    gets a foreign key to it.

    Args:
        attributes: The universal set of attributes.
        fds: The FDs, as pairs of sets of qualified names.
        names: Optional table names per key. The default is R<n>_<key attributes>.

    Returns:
        The schema.
    """
    by_q = {a.qname: a for a in attributes}
    rels = relations(frozenset(by_q), fds)
    tnames = [_table_name(i, key, names) for i, (_, key) in enumerate(rels)]
    cols = [_column_names(sorted(attrs, key=lambda q: (q not in key, q))) for attrs, key in rels]
    tables = []
    for i, (attrs, key) in enumerate(rels):
        name, c = tnames[i], cols[i]
        incs = [
            Inclusion(from_table=name, from_attrs=[c[q] for q in sorted(okey)],
                      to_table=tnames[j], to_attrs=[cols[j][q] for q in sorted(okey)])
            for j, (_, okey) in enumerate(rels)
            if j != i and okey <= attrs and okey != key
        ]  # fmt: skip
        tables.append(Table(
            name=name,
            attributes=[Attribute(table=name, name=c[q], dtype=by_q[q].dtype) for q in c],
            keys=[Key(table=name, attrs=[c[q] for q in sorted(key)], primary=True)],
            inclusions=incs,
        ))  # fmt: skip
    return Schema(tables=tables)


def _representatives(contract: Contract) -> dict[str, str]:
    parent = {a.qname: a.qname for a in contract.attributes}

    def find(x: str) -> str:
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for inc in contract.inclusions:
        for f, t in zip(inc.from_attrs, inc.to_attrs, strict=True):
            a, b = find(f"{inc.from_table}.{f}"), find(f"{inc.to_table}.{t}")
            if a != b:
                parent[a] = b
    return {q: find(q) for q in parent}


def from_contract(contract: Contract) -> Schema:
    """Synthesize a 3NF schema from an LLM contract (configuration C4).

    Attributes linked by an inclusion dependency are one attribute of the universal relation,
    named after the referenced side. Each key K of table T gives the FD K -> attributes of T.
    Each FD of the contract is used as stated. A relation whose key is the primary key of a
    contract table takes the name of that table.

    Args:
        contract: The contract.

    Returns:
        The synthesized schema.
    """
    rep = _representatives(contract)
    by_q = {a.qname: a for a in contract.attributes}
    attrs = [by_q[q] for q in sorted(set(rep.values()))]
    fds: FDSet = []
    for k in contract.keys:
        cols = frozenset(rep[a.qname] for a in contract.attributes if a.table == k.table)
        fds.append((frozenset(rep[f"{k.table}.{a}"] for a in k.attrs), cols))
    for fd in contract.fds:
        lhs = frozenset(rep[f"{fd.table}.{a}"] for a in fd.lhs)
        fds.append((lhs, frozenset(rep[f"{fd.table}.{a}"] for a in fd.rhs)))
    names = {
        frozenset(rep[f"{k.table}.{a}"] for a in k.attrs): k.table
        for k in contract.keys
        if k.primary
    }
    return synthesize(attrs, fds, names)
