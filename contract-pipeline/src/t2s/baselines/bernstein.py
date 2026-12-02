"""Bernstein 3NF synthesis (Bernstein, 1976), baseline C4 (brief section 4.10).

Steps: (1) compute a minimal cover, (2) make one relation per left side with all its right
sides, (3) add a relation that holds a key of the universal relation when no relation
holds one, (4) drop a relation whose attributes are a subset of another relation.
"""

from itertools import combinations

from t2s.model import Attribute, Contract, Inclusion, Key, NotNull, Schema, Table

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
    """Return one candidate key of the universal relation, the smallest in sorted order.

    An attribute on no right side is in every key, so the search adds attributes to those.
    """
    core = universe - frozenset().union(*(rhs for _, rhs in fds))
    rest = sorted(universe - core)
    for size in range(len(rest) + 1):
        for combo in combinations(rest, size):
            if closure(core | frozenset(combo), fds) == universe:
                return core | frozenset(combo)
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


Layout = tuple[list[tuple[frozenset[str], frozenset[str]]], list[str], list[dict[str, str]]]


def layout(
    universe: frozenset[str], fds: FDSet, names: dict[frozenset[str], str] | None = None
) -> Layout:
    """Return the relations, their table names, and per relation the column name of each qname."""
    rels = relations(universe, fds)
    tnames = [_table_name(i, key, names) for i, (_, key) in enumerate(rels)]
    # A model can give two keys one name (T109, 9b: four tables named Answer_Map); number repeats.
    # ponytail: Answer_Map_2 could still clash with a given name Answer_Map_2; none seen.
    tnames = [n if tnames[:i].count(n) == 0 else f"{n}_{tnames[:i].count(n) + 1}"
              for i, n in enumerate(tnames)]  # fmt: skip
    cols = [_column_names(sorted(attrs, key=lambda q: (q not in key, q))) for attrs, key in rels]
    return rels, tnames, cols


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
    rels, tnames, cols = layout(frozenset(by_q), fds, names)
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


def _inputs(
    contract: Contract, rep: dict[str, str]
) -> tuple[list[Attribute], FDSet, dict[frozenset[str], str]]:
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
    return attrs, fds, names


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
    return synthesize(*_inputs(contract, _representatives(contract)))


def _home(table: str, contract: Contract, rep: dict[str, str], rels: list[tuple[
    frozenset[str], frozenset[str]]]) -> int:  # fmt: skip
    """Return the relation that a contract table landed in.

    It is the relation keyed by the table's primary key, else the relation that holds the most
    of the table's attributes (the first one on a tie).
    """
    pk = next((k for k in contract.keys if k.table == table and k.primary), None)
    if pk is not None:
        key = frozenset(rep[f"{table}.{a}"] for a in pk.attrs)
        for i, (_, rkey) in enumerate(rels):
            if rkey == key:
                return i
    mine = {rep[a.qname] for a in contract.attributes if a.table == table}
    return max(range(len(rels)), key=lambda i: (len(rels[i][0] & mine), -i))


def from_contract_plus(contract: Contract) -> tuple[Schema, list[str]]:
    """Synthesize as C4, then apply the LLM inclusions and NOT NULLs (configuration C4+, D9).

    Each inclusion becomes a FOREIGN KEY on the relation that its from-table landed in, to the
    relation keyed by its to-attributes. Each NOT NULL goes on its column in the relation that
    its table landed in. A constraint whose attributes are not in that relation, or whose
    target is not the key of a relation, is dropped and recorded.

    Args:
        contract: The contract.

    Returns:
        The schema, and one note per dropped constraint.
    """
    rep = _representatives(contract)
    attrs, fds, names = _inputs(contract, rep)
    schema = synthesize(attrs, fds, names)
    rels, tnames, cols = layout(frozenset(a.qname for a in attrs), fds, names)
    incs: list[list[Inclusion]] = [list(t.inclusions) for t in schema.tables]
    nns: list[list[NotNull]] = [list(t.not_nulls) for t in schema.tables]
    notes: list[str] = []
    for inc in contract.inclusions:
        dst = frozenset(rep[f"{inc.to_table}.{a}"] for a in inc.to_attrs)
        i = _home(inc.from_table, contract, rep, rels)
        j = next((k for k, (_, key) in enumerate(rels) if key == dst), None)
        if j is None or j == i or not dst <= rels[i][0]:
            notes.append(f"c4+: dropped {inc.from_table}{inc.from_attrs} -> "
                         f"{inc.to_table}{inc.to_attrs}")  # fmt: skip
            continue
        fk = Inclusion(from_table=tnames[i], from_attrs=[cols[i][q] for q in sorted(dst)],
                       to_table=tnames[j], to_attrs=[cols[j][q] for q in sorted(dst)])  # fmt: skip
        if fk not in incs[i]:
            incs[i].append(fk)
    for nn in contract.not_nulls:
        q, i = rep[f"{nn.table}.{nn.attr}"], _home(nn.table, contract, rep, rels)
        if q not in rels[i][0]:
            notes.append(f"c4+: dropped NOT NULL {nn.table}.{nn.attr}")
            continue
        n = NotNull(table=tnames[i], attr=cols[i][q])
        if n not in nns[i]:
            nns[i].append(n)
    tables = [t.model_copy(update={"inclusions": incs[i], "not_nulls": nns[i]})
              for i, t in enumerate(schema.tables)]  # fmt: skip
    return Schema(tables=tables), notes
