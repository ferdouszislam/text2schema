"""Normal-form check of a contract, and a Z3 repair that puts it in BCNF or 3NF (T91).

Columns are qualified names (table.column). Each table has its own FDs: K -> all its columns
for each key K, and the FDs of the contract and the extra FDs (for example from the model) on
that table. A table that gets a moved column q also gets its primary key -> q. FDs are never
carried across a foreign key: two references to one table (home team, away team) stay two
things, which Bernstein's universal relation merges.

The check. A table is in BCNF when, for each set X of its columns, the closure of X in the
table is X or all the columns. It is in 3NF when each column that breaks this is prime (in a
candidate key of the table). All sets X are tried for a table with at most MAX columns; for a
larger table only the left sides of the FDs are tried, and every column counts as not prime.

The repair. Z3 (Optimize) places each column that a non-key left side X of its table
determines: it stays, or it moves to the table that X references by a foreign key (the
column belongs to that thing), or it moves to a new table with the primary key X. Left sides,
key columns and foreign-key columns stay. The objective is first the fewest new tables, then
the fewest moved columns. Then the check runs on each table. Each violation (X, A, b) is
added back as the clause "this table does not hold X, A and b" (for 3NF: "this table does
not hold exactly these columns"), and Z3 solves again (counterexample-guided synthesis).
BCNF is tried first, then 3NF. Each move is lossless: X is the key of the table that gets
the column, and the old table keeps X.

What this does that Bernstein synthesis (C4) does not:
  1. It starts from the tables of the contract, not one universal relation, so table names,
     column names, self-references and two references to one table stay.
  2. It moves a column to an existing table when its left side references that table;
     Bernstein makes a new relation per left side (and T75 made a duplicate table).
  3. Z3 picks the layout by an objective; Bernstein's result depends on the minimal cover.
  4. It reaches BCNF when it can, and says which form holds; Bernstein stops at 3NF.
  5. It keeps the foreign keys, NOT NULL rules and keys; C4 drops many of them.
  6. Dependency preservation is checked after the repair (preserved()).
  7. FDs never cross a foreign key, so two references to one table stay apart.
"""

import threading
from itertools import combinations

import z3

from t2s.baselines.bernstein import closure
from t2s.model import FD, Attribute, Contract, Inclusion, Key, NotNull

MAX = 14
Pairs = list[tuple[frozenset[str], frozenset[str]]]
Witness = tuple[frozenset[str], str, str]
_LOCK = threading.Lock()  # Z3 objects of two threads must not be freed at the same time


def table_fds(c: Contract, extra: list[FD]) -> dict[str, Pairs]:
    """Return the FDs of each table: its keys, and its FDs in the contract and in extra."""
    cols, out = _cols(c), dict[str, Pairs]()
    for k in c.keys:
        out.setdefault(k.table, []).append(
            (frozenset(f"{k.table}.{a}" for a in k.attrs), frozenset(cols[k.table]))
        )
    for f in [*c.fds, *extra]:
        lhs, rhs = (frozenset(f"{f.table}.{a}" for a in xs) for xs in (f.lhs, f.rhs))
        out.setdefault(f.table, []).append((lhs, rhs))
    return out


def candidate_keys(cols: frozenset[str], fds: Pairs) -> list[frozenset[str]]:
    """Return the candidate keys of a table (minimal column sets whose closure holds all)."""
    keys: list[frozenset[str]] = []
    for n in range(1, len(cols) + 1):
        for xs in combinations(sorted(cols), n):
            s = frozenset(xs)
            if not any(k <= s for k in keys) and closure(s, fds) >= cols:
                keys.append(s)
    return keys


def violation(cols: frozenset[str], fds: Pairs, form: str = "bcnf") -> Witness | None:
    """Return (X, A, b): X -> A holds in the table, b is outside the closure of X (so X is no
    superkey), and, for form "3nf", A is not prime. Return None when the table is in the form.
    """
    small = len(cols) <= MAX
    lefts = (
        (frozenset(x) for n in range(1, len(cols)) for x in combinations(sorted(cols), n))
        if small
        else (lhs for lhs, _ in fds if lhs < cols)
    )
    prime = frozenset[str]().union(*candidate_keys(cols, fds)) if form == "3nf" and small else None
    for x in lefts:
        got = closure(x, fds) & cols
        bad = sorted(got - x - (prime or frozenset()))
        if bad and got != cols:
            return x, bad[0], min(cols - got)
    return None


def not_in(c: Contract, extra: list[FD], form: str = "3nf") -> list[str]:
    """Return the tables of c that are not in the normal form under their keys and FDs."""
    tf = table_fds(c, extra)
    return [t for t, qs in _cols(c).items()
            if violation(frozenset(qs), tf.get(t, []), form) is not None]  # fmt: skip


def preserved(layout: list[frozenset[str]], fds: Pairs) -> int:
    """Return how many FDs the tables of the layout still imply (Ullman's test)."""
    n = 0
    for lhs, rhs in fds:
        z, grew = set(lhs), True
        while grew:
            grew = False
            for s in layout:
                more = (closure(frozenset(z & s), fds) & s) - z
                if more:
                    z |= more
                    grew = True
        n += rhs <= z
    return n


def _cols(c: Contract) -> dict[str, list[str]]:
    out: dict[str, list[str]] = {}
    for a in c.attributes:
        out.setdefault(a.table, []).append(a.qname)
    return out


Plan = dict[str, set[tuple[str, frozenset[str]]]]  # column -> places (table, left side)


def places(c: Contract, tf: dict[str, Pairs]) -> Plan:
    """Return, for each column that can move, the places it can go: (table, X) where the table
    is the referenced table of X, or "" for a new table with the primary key X."""
    cols, plan = _cols(c), Plan()
    for t, qs in cols.items():
        tc, fds = frozenset(qs), tf.get(t, [])
        fixed = {f"{t}.{a}" for k in c.keys if k.table == t for a in k.attrs}
        fixed |= {f"{t}.{a}" for i in c.inclusions if i.from_table == t for a in i.from_attrs}
        fixed |= {x for lhs, _ in fds if lhs <= tc for x in lhs}
        for lhs, _ in fds:
            if not lhs <= tc or closure(lhs, fds) >= tc:
                continue
            xs = sorted(a.split(".", 1)[1] for a in lhs)
            ref = next((i.to_table for i in c.inclusions if i.from_table == t != i.to_table
                        and sorted(i.from_attrs) == xs
                        and any(k.primary and k.table == i.to_table and k.attrs == i.to_attrs
                                for k in c.keys)), "")  # fmt: skip
            for q in (closure(lhs, fds) & tc) - lhs - fixed:
                plan.setdefault(q, set()).add((ref, lhs))
    return plan


Layout = dict[str | frozenset[str], frozenset[str]]  # table name or new key -> its columns


class _Model:
    """The Z3 variables of one repair: each movable column stays or goes to one place."""

    def __init__(self, c: Contract, tf: dict[str, Pairs], ctx: z3.Context) -> None:
        plan = places(c, tf)
        self.cols, self.plan, self.ctx = _cols(c), plan, ctx
        self.stay = {q: z3.Bool(f"stay {q}", ctx) for q in plan}
        self.go = {(q, _slot(p)): z3.Bool(f"go {q} {sorted(p[1])} {p[0]}", ctx)
                   for q, ps in plan.items() for p in ps}  # fmt: skip
        self.new = {p[1] for ps in plan.values() for p in ps if not p[0]}
        self.used = {k: z3.Or(*[v for (_, s), v in self.go.items() if s == k], ctx)
                     for k in self.new}  # fmt: skip
        pks = {k.table: frozenset(f"{k.table}.{a}" for a in k.attrs) for k in c.keys if k.primary}
        self.fds: dict[str | frozenset[str], Pairs] = {t: tf.get(t, []) for t in self.cols}
        for q, ps in plan.items():
            for t, _ in ps:
                if t:
                    self.fds[t] = [*self.fds[t], (pks[t], frozenset([q]))]
        for k in self.new:
            self.fds[k] = tf[sorted(k)[0].split(".", 1)[0]]
        self.opt = z3.Optimize(ctx=ctx)
        for q in plan:
            opts = [self.stay[q], *[v for (r, _), v in self.go.items() if r == q]]
            self.opt.add(z3.PbEq([(v, 1) for v in opts], 1))
        cost = [z3.If(u, 10, 0) for u in self.used.values()]
        cost += [z3.If(s, 0, 1) for s in self.stay.values()]
        self.opt.minimize(z3.Sum(*cost) if cost else z3.IntVal(0, ctx))

    def member(self, slot: str | frozenset[str], q: str) -> z3.BoolRef | bool:
        """Return when column q is in the slot: True, False, or a Z3 condition."""
        if isinstance(slot, frozenset) and q in slot:
            return self.used[slot]
        if not isinstance(slot, frozenset) and q in self.cols[slot]:
            return self.stay.get(q, True)
        return self.go.get((q, slot), False)

    def slots(self) -> list[str | frozenset[str]]:
        return [*self.cols, *sorted(self.new, key=sorted)]

    def candidates(self, slot: str | frozenset[str]) -> set[str]:
        """Return the columns that can be in the slot."""
        own = self.cols.get(slot, []) if isinstance(slot, str) else slot
        return {*own, *self.plan}

    def layout(self, m: z3.ModelRef) -> Layout:
        """Return the columns of each used table in the model m."""
        out: Layout = {}
        for s in self.slots():
            qs = {q for q in self.candidates(s) if _true(m, self.member(s, q))}
            if qs:
                out[s] = frozenset(qs)
        return out

    def block(self, w: Witness | None, slot: str | frozenset[str], cols: frozenset[str]) -> None:
        """Forbid the witness (BCNF), or these exact columns (3NF), in the slot."""
        if w is not None:
            ms = [self.member(slot, q) for q in {*w[0], w[1], w[2]}]
            self.opt.add(z3.Not(z3.And(*[x for x in ms if not isinstance(x, bool)], self.ctx)))
            return
        cand = self.candidates(slot)
        lits = []
        for q in cand:
            b = self.member(slot, q)
            if b is True or b is False:
                continue
            lits.append(b if q in cols else z3.Not(b))
        self.opt.add(z3.Not(z3.And(*lits, self.ctx)))


def _slot(p: tuple[str, frozenset[str]]) -> str | frozenset[str]:
    return p[0] or p[1]


def _true(m: z3.ModelRef, b: z3.BoolRef | bool) -> bool:
    return b if isinstance(b, bool) else z3.is_true(m.eval(b, model_completion=True))


def solve(
    c: Contract, tf: dict[str, Pairs], form: str, rounds: int = 60
) -> tuple[Layout | None, list[Pairs], int]:
    """Return the layout that Z3 finds in the normal form (or None), the FDs of its tables,
    and the rounds used."""
    with _LOCK:
        mdl = _Model(c, tf, z3.Context())
        for n in range(1, rounds + 1):
            if mdl.opt.check() != z3.sat:
                return None, [], n
            lay = mdl.layout(mdl.opt.model())
            bad = [(s, cs, violation(cs, mdl.fds[s], form)) for s, cs in lay.items()]
            bad = [b for b in bad if b[2] is not None]
            if not bad:
                return lay, [mdl.fds[s] for s in lay], n
            for s, cs, w in bad:
                mdl.block(w if form == "bcnf" else None, s, cs)
        return None, [], rounds


def _new_name(lhs: frozenset[str], c: Contract) -> str:
    """Return the name of a new table keyed by lhs: the key without "_id", else table_key."""
    t, names = sorted(lhs)[0].split(".", 1)[0], [q.split(".", 1)[1] for q in sorted(lhs)]
    base = names[0][:-3] if len(names) == 1 and names[0].lower().endswith("_id") else ""
    taken = {a.table.lower() for a in c.attributes}
    return base if base and base.lower() not in taken else f"{t}_{'_'.join(names)}"


def _dup(name: str, table: str, have: set[str]) -> bool:
    """Return True when a moved column names a column the table has (customer_name = name)."""
    low, pre = name.lower(), {table.lower(), table.lower().rstrip("s")}
    return low in have or any(low == f"{p}_{h}" for p in pre for h in have)


def rebuild(c: Contract, lay: Layout) -> Contract:
    """Return the contract with the columns of each table as in the layout."""
    by_q, order = {a.qname: a for a in c.attributes}, [a.qname for a in c.attributes]
    nn = {f"{n.table}.{n.attr}" for n in c.not_nulls}
    attrs: list[Attribute] = []
    keys = [k for k in c.keys if k.table in lay]
    incs = list(c.inclusions)
    nns: list[NotNull] = []
    for s, qs in lay.items():
        t = s if isinstance(s, str) else _new_name(s, c)
        have: set[str] = set()
        for q in sorted(qs, key=lambda q: (by_q[q].table != t, order.index(q))):
            a = by_q[q]
            if (a.table != t and _dup(a.name, t, have)) or a.name.lower() in have:
                continue
            have.add(a.name.lower())
            attrs.append(Attribute(table=t, name=a.name, dtype=a.dtype))
            nns += [NotNull(table=t, attr=a.name)] if q in nn else []
        if isinstance(s, frozenset):
            xs, src = [q.split(".", 1)[1] for q in sorted(s)], sorted(s)[0].split(".", 1)[0]
            keys.append(Key(table=t, attrs=xs, primary=True))
            incs.append(Inclusion(from_table=src, from_attrs=xs, to_table=t, to_attrs=xs))
    left = {(a.table, a.name) for a in attrs}
    fds = [f for f in c.fds if all((f.table, x) in left for x in [*f.lhs, *f.rhs])]
    return c.model_copy(update={"attributes": attrs, "keys": keys, "fds": fds,
                                "inclusions": incs, "not_nulls": nns})  # fmt: skip


def _joined(c: Contract, tf: dict[str, Pairs], lay: Layout) -> list[frozenset[str]]:
    """Return the tables of the layout; a table that got a column q through the reference
    R[X] -> T also lists R.X, the same values as its key, for the preservation test."""
    plan = places(c, tf)
    return [qs | {x for q in qs if q in plan for r, lhs in plan[q] if r == k for x in lhs}
            for k, qs in lay.items()]  # fmt: skip


def repair(c: Contract, extra: list[FD]) -> tuple[Contract, dict[str, int]]:
    """Return the contract in BCNF (else 3NF) under its FDs and the extra FDs, and counts.

    The contract is unchanged when it is already in BCNF or when Z3 finds no layout.
    """
    tf, cols = table_fds(c, extra), {t: frozenset(qs) for t, qs in _cols(c).items()}
    every = [f for fs in tf.values() for f in fs]
    info = {
        f"tables not in {f.upper()} before": sum(
            violation(cs, tf.get(t, []), f) is not None for t, cs in cols.items()
        )
        for f in ("bcnf", "3nf")
    }
    pre = preserved(list(cols.values()), every)
    if not info["tables not in BCNF before"]:
        return c, info
    for form in ("bcnf", "3nf"):
        lay, fds, n = solve(c, tf, form)
        info["Z3 rounds"] = info.get("Z3 rounds", 0) + n
        if lay is not None:
            info[f"repaired to {form.upper()}"] = 1
            info["new tables"] = sum(isinstance(k, frozenset) for k in lay)
            info["columns moved to an existing table"] = sum(
                not q.startswith(f"{k}.") for k, qs in lay.items() if isinstance(k, str) for q in qs
            )
            info["FDs lost by the repair"] = pre - preserved(_joined(c, tf, lay), every)
            info["tables not in 3NF after"] = sum(
                violation(cs, f, "3nf") is not None for cs, f in zip(lay.values(), fds, strict=True)
            )
            return rebuild(c, lay), info
    info["no layout found"] = 1
    return c, info
