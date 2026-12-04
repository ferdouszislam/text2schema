import random

import pytest

from t2s.model import FD, Attribute, Constraint, Contract, Inclusion, Key, NotNull
from t2s.verify.check import check_contracts
from t2s.verify.exact import OutsideFragment, Theory

COLS = [("R", "a"), ("R", "b"), ("S", "c"), ("S", "d")]


def contract(*rules: Constraint, cols: list[tuple[str, str]] = COLS) -> Contract:
    """Return a contract with no nulls over cols and the rules."""
    return Contract(
        attributes=[Attribute(table=t, name=n, dtype="int") for t, n in cols],
        keys=[r for r in rules if isinstance(r, Key)],
        fds=[r for r in rules if isinstance(r, FD)],
        inclusions=[r for r in rules if isinstance(r, Inclusion)],
        not_nulls=[NotNull(table=t, attr=n) for t, n in cols],
        source="llm",
    )


def z3_implies(c: Contract, rule: Constraint, k: int, live: bool = True) -> bool:
    """Return True when Z3 finds no database of k rows per table that meets c and breaks rule."""
    spec = contract(rule, cols=[(a.table, a.name) for a in c.attributes])
    res = check_contracts(c, spec, k, 10, live=live)
    return not [v for v in res.violations if v.direction == "too_weak" and v.constraint == rule]


def inc(s: str, d: str) -> Inclusion:
    (t1, a1), (t2, a2) = s.split("."), d.split(".")
    return Inclusion(from_table=t1, from_attrs=[a1], to_table=t2, to_attrs=[a2])


def test_finite_cycle_reverses_fd_and_inclusion() -> None:
    # a -> b gives |b| <= |a|; R[a] in R[b] gives |a| <= |b|; so both reverse (finite only)
    th = Theory(contract(FD(table="R", lhs=["a"], rhs=["b"]), inc("R.a", "R.b")))
    assert th.implies(FD(table="R", lhs=["b"], rhs=["a"]))
    assert th.implies(inc("R.b", "R.a"))
    assert not Theory(contract(FD(table="R", lhs=["a"], rhs=["b"]))).implies(inc("R.b", "R.a"))


def test_foreign_key_does_not_reverse_but_exactly_k_rows_says_it_does() -> None:
    c = contract(Key(table="R", attrs=["a"], primary=True), Key(table="S", attrs=["c"],
                 primary=True), inc("R.a", "S.c"))  # fmt: skip
    back = inc("S.c", "R.a")
    assert not Theory(c).implies(back)
    assert not z3_implies(c, back, 3, live=True)  # S can have more rows than R
    assert z3_implies(c, back, 3, live=False)  # the old encoding: both tables have 3 rows


def test_key_needs_a_declared_key() -> None:
    fd_only = Theory(contract(FD(table="R", lhs=["a"], rhs=["b"])))
    assert not fd_only.implies(Key(table="R", attrs=["a"], primary=True))  # rows can repeat
    keyed = Theory(contract(Key(table="R", attrs=["a"], primary=True)))
    assert keyed.implies(Key(table="R", attrs=["a", "b"], primary=False))
    assert keyed.implies(NotNull(table="R", attr="b"))


def test_composite_inclusion_is_outside_the_fragment() -> None:
    two = Inclusion(from_table="R", from_attrs=["a", "b"], to_table="S", to_attrs=["c", "d"])
    with pytest.raises(OutsideFragment):
        Theory(contract(two))
    with pytest.raises(OutsideFragment):
        Theory(contract()).implies(two)


def _rule(rng: random.Random) -> Constraint:
    t, cols = rng.choice([("R", ["a", "b"]), ("S", ["c", "d"])])
    kind = rng.randrange(3)
    if kind == 0:
        return Key(table=t, attrs=rng.sample(cols, rng.randint(1, 2)), primary=True)
    if kind == 1:
        x, y = rng.sample(cols, 2)
        return FD(table=t, lhs=[x], rhs=[y])
    s, d = rng.sample([f"{t}.{n}" for t, n in COLS], 2)
    return inc(s, d)


def test_exact_agrees_with_z3_up_to_four_rows_on_random_contracts() -> None:
    rng = random.Random(85)
    for _ in range(60):
        c = contract(*[_rule(rng) for _ in range(rng.randint(1, 4))])
        target = _rule(rng)
        assert Theory(c).implies(target) == z3_implies(c, target, 4), (c, target)
