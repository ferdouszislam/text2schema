"""Exact finite implication for keys, FDs and unary inclusions (T85).

Cosmadakis, Kanellakis and Vardi (JACM 37(1), 1990) show that finite implication of FDs and
unary inclusion dependencies (UINDs) is decidable in polynomial time. This module uses their
cardinality argument. In a finite database, a UIND R[a] in S[b] gives |R[a]| <= |S[b]|, and a
unary FD a -> b in R gives |R[b]| <= |R[a]|. When these inequalities make a cycle, every value
on the cycle is equal. A UIND on the cycle then holds in reverse (S[b] in R[a]), and an FD on
the cycle holds in reverse (b -> a). The checker adds the reversed rules, closes the FDs with
the Armstrong rules and the UINDs by transitivity, and repeats until nothing changes.

Semantics: finite tables of any size; rows can repeat unless the table has a key; no nulls.
A key K of R means that no two rows of R agree on K, so it is the FD K -> all columns of R plus
no repeated rows. Only a declared key forbids repeated rows. NOT NULL always holds.
An inclusion over two or more columns is outside the fragment: in general, implication is then
undecidable (Mitchell 1983; Chandra and Vardi 1985), and the checker refuses the contract.
"""

from t2s.model import FD, Constraint, Contract, Inclusion, Key, NotNull

Rule = tuple[str, frozenset[str], frozenset[str]]  # table, left side, right side


class OutsideFragment(ValueError):
    """The contract has an inclusion over two or more columns."""


class Theory:
    """The rules that a contract implies over finite databases with no nulls."""

    def __init__(self, c: Contract) -> None:
        """Read the contract and add the rules that the cardinality cycles force."""
        if any(len(i.from_attrs) != 1 for i in c.inclusions):
            raise OutsideFragment("an inclusion over two or more columns")
        self.cols: dict[str, set[str]] = {}
        for a in c.attributes:
            self.cols.setdefault(a.table, set()).add(a.name)
        self.keyed = {k.table for k in c.keys}
        self.fds: set[Rule] = {(k.table, frozenset(k.attrs), frozenset(self.cols[k.table]))
                               for k in c.keys}  # fmt: skip
        self.fds |= {(f.table, frozenset(f.lhs), frozenset(f.rhs)) for f in c.fds}
        self.uinds = {(f"{i.from_table}.{i.from_attrs[0]}", f"{i.to_table}.{i.to_attrs[0]}")
                      for i in c.inclusions}  # fmt: skip
        while self._reverse():
            pass

    def closure(self, table: str, attrs: set[str]) -> set[str]:
        """Return the columns that the FDs of the table determine from attrs."""
        out, grew = set(attrs), True
        while grew:
            grew = False
            for t, lhs, rhs in self.fds:
                if t == table and lhs <= out and not rhs <= out:
                    out |= rhs
                    grew = True
        return out

    def _reverse(self) -> bool:
        """Add the reversed UINDs and FDs on cardinality cycles; return True when some is new."""
        unary = [(t, a, b) for t, cs in self.cols.items() for a in cs
                 for b in self.closure(t, {a}) - {a}]  # fmt: skip
        edges = set(self.uinds) | {(f"{t}.{b}", f"{t}.{a}") for t, a, b in unary}
        reach = _reach(edges)
        new_u = {(d, s) for s, d in self.uinds if s in reach.get(d, set())} - self.uinds
        new_f = {(t, frozenset({b}), frozenset({a})) for t, a, b in unary
                 if f"{t}.{b}" in reach.get(f"{t}.{a}", set())} - self.fds  # fmt: skip
        self.uinds |= new_u
        self.fds |= new_f
        return bool(new_u or new_f)

    def implies(self, c: Constraint) -> bool:
        """Return True when every finite database with no nulls that meets the contract meets c."""
        match c:
            case Key():
                return (
                    c.table in self.keyed
                    and self.closure(c.table, set(c.attrs)) >= self.cols[c.table]
                )
            case FD():
                return set(c.rhs) <= self.closure(c.table, set(c.lhs))
            case Inclusion():
                if len(c.from_attrs) != 1:
                    raise OutsideFragment("an inclusion over two or more columns")
                s, d = f"{c.from_table}.{c.from_attrs[0]}", f"{c.to_table}.{c.to_attrs[0]}"
                return s == d or d in _reach(self.uinds).get(s, set())
            case NotNull():
                return True


def _reach(edges: set[tuple[str, str]]) -> dict[str, set[str]]:
    """Return, for each node, the nodes that a path of one or more edges reaches."""
    nxt: dict[str, set[str]] = {}
    for u, v in edges:
        nxt.setdefault(u, set()).add(v)
    out: dict[str, set[str]] = {}
    for start in nxt:
        seen, todo = set[str](), list(nxt[start])
        while todo:
            n = todo.pop()
            if n not in seen:
                seen.add(n)
                todo.extend(nxt.get(n, ()))
        out[start] = seen
    return out
