"""Z3 check of BCNF and 3NF for one table (T95), and the enumeration that it replaced.

Columns are names; fds is a list of (left side, right side). The FDs can name columns that
the table does not have: the closure is taken under all FDs and then cut to the table.

The encoding. One Bool per column of the table says "the column is in X". The closure of X
is a formula: round 0 is X; in the next round a column is in when it was in, or when some FD
with the column on its right has all its left columns in. After one round per FD nothing can
change, so the last round is the closure of X. With it:
  superkey(X)   each column of the table is in the closure of X
  prime(A)      Z3 finds a set K with A in K, superkey(K) and not superkey(K without A).
                (Such a K holds a candidate key with A; a candidate key with A is such a K.)
  violation     Z3 finds X, A and b in the table with: A in the closure of X, A not in X,
                b not in the closure of X, and, for 3NF, A not prime.
No such X, A, b (unsat) proves that the table is in the normal form for these FDs. This holds
for a table of any size. violation_enum tries all sets X only up to MAX columns.
Z3 (Optimize) returns the same witness as violation_enum on tables up to MAX columns: the
smallest X, then the first X in the order of the sorted columns, then the first A, the first b.
"""

import threading
from itertools import combinations

import z3

from t2s.baselines.bernstein import closure

MAX = 14
Pairs = list[tuple[frozenset[str], frozenset[str]]]
Witness = tuple[frozenset[str], str, str]
LOCK = threading.RLock()  # Z3 objects of two threads must not be freed at the same time


def _closure(x: dict[str, z3.BoolRef], fds: Pairs, ctx: z3.Context) -> dict[str, z3.BoolRef]:
    """Return, for each column that the table or an FD names, the formula "in the closure"."""
    names = set(x) | {c for lhs, rhs in fds for c in lhs | rhs}
    cur = {c: x.get(c, z3.BoolVal(False, ctx)) for c in names}
    for _ in fds:
        cur = {c: z3.Or(cur[c], *[z3.And(*[cur[a] for a in lhs], ctx) for lhs, rhs in fds
                                  if c in rhs], ctx) for c in names}  # fmt: skip
    return cur


def is_prime(a: str, cols: frozenset[str], fds: Pairs) -> bool:
    """Return True when Z3 finds a candidate key of the table that holds column a."""
    with LOCK:
        ctx = z3.Context()
        k = {c: z3.Bool(c, ctx) for c in sorted(cols)}
        less = {**k, a: z3.BoolVal(False, ctx)}
        full, cut = _closure(k, fds, ctx), _closure(less, fds, ctx)
        s = z3.Solver(ctx=ctx)
        s.add(k[a], *[full[c] for c in cols], z3.Not(z3.And(*[cut[c] for c in cols], ctx)))
        return bool(s.check() == z3.sat)


Vars = dict[str, z3.BoolRef]


def _problem(order: list[str], free: list[str], fds: Pairs,
             ctx: z3.Context) -> tuple[z3.Optimize, Vars, Vars, Vars]:  # fmt: skip
    """Return the Z3 problem "find X, A and b", and its variables. free: the columns for A."""
    x, a, b = ({c: z3.Bool(f"{n} {c}", ctx) for c in order} for n in "xab")
    got, opt = _closure(x, fds, ctx), z3.Optimize(ctx=ctx)
    opt.add(z3.PbEq([(v, 1) for v in a.values()], 1), z3.PbEq([(v, 1) for v in b.values()], 1))
    for c in order:
        ok = z3.And(got[c], z3.Not(x[c]), ctx) if c in free else z3.BoolVal(False, ctx)
        opt.add(z3.Implies(a[c], ok), z3.Implies(b[c], z3.Not(got[c])))
    n = len(order)
    opt.minimize(z3.Sum(*[z3.If(v, 1, 0) for v in x.values()]))
    opt.maximize(z3.Sum(*[z3.If(x[c], 2 ** (n - i), 0) for i, c in enumerate(order)]))
    for pick in (a, b):
        opt.minimize(z3.Sum(*[z3.If(pick[c], i, 0) for i, c in enumerate(order)]))
    return opt, x, a, b


def violation(cols: frozenset[str], fds: Pairs, form: str = "bcnf") -> Witness | None:
    """Return (X, A, b): X -> A holds in the table, b is outside the closure of X (so X is no
    superkey), and, for form "3nf", A is not prime. Return None when Z3 proves that the table
    is in the form.
    """
    order = sorted(cols)
    free = [a for a in order if form != "3nf" or not is_prime(a, cols, fds)]
    with LOCK:
        opt, *sets = _problem(order, free, fds, z3.Context())
        if opt.check() != z3.sat:
            return None
        m = opt.model()
        on = [[c for c in order if z3.is_true(m.eval(v[c], model_completion=True))] for v in sets]
        return frozenset(on[0]), on[1][0], on[2][0]


def smt(cols: frozenset[str], fds: Pairs, form: str = "bcnf") -> str:
    """Return the problem of violation as SMT-LIB text (what Z3 gets), for display."""
    order = sorted(cols)
    free = [a for a in order if form != "3nf" or not is_prime(a, cols, fds)]
    with LOCK:
        return str(_problem(order, free, fds, z3.Context())[0].sexpr())


def candidate_keys(cols: frozenset[str], fds: Pairs) -> list[frozenset[str]]:
    """Return the candidate keys of a table (minimal column sets whose closure holds all)."""
    keys: list[frozenset[str]] = []
    for n in range(1, len(cols) + 1):
        for xs in combinations(sorted(cols), n):
            s = frozenset(xs)
            if not any(k <= s for k in keys) and closure(s, fds) >= cols:
                keys.append(s)
    return keys


def violation_enum(cols: frozenset[str], fds: Pairs, form: str = "bcnf") -> Witness | None:
    """Return the witness of violation by enumeration (the check before T95; no solver).

    All sets X are tried for a table with at most MAX columns; for a larger table only the
    left sides of the FDs are tried, and every column counts as not prime.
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
