from t2s.model import FD, Attribute, Contract, Inclusion, Key
from t2s.nf_check import violation
from t2s.normal import not_in, preserved, repair, table_fds


def contract(cols: dict[str, list[str]], pks: dict[str, list[str]],
             incs: list[Inclusion] = ()) -> Contract:  # type: ignore[assignment]  # fmt: skip
    """Return a contract with the columns, the primary keys and the inclusions."""
    return Contract(
        attributes=[Attribute(table=t, name=n, dtype="int") for t, ns in cols.items() for n in ns],
        keys=[Key(table=t, attrs=a, primary=True) for t, a in pks.items()],
        inclusions=list(incs),
        source="llm",
    )


def fk(s: str, x: str, d: str, y: str) -> Inclusion:
    return Inclusion(from_table=s, from_attrs=[x], to_table=d, to_attrs=[y])


def cols_of(c: Contract, t: str) -> list[str]:
    return [a.name for a in c.attributes if a.table == t]


def test_3nf_allows_a_prime_column_that_bcnf_does_not() -> None:
    c = contract({"A": ["street", "city", "zip"]}, {"A": ["street", "city"]})
    zip_city = FD(table="A", lhs=["zip"], rhs=["city"])
    fds, t = table_fds(c, [zip_city])["A"], frozenset({"A.street", "A.city", "A.zip"})
    assert violation(t, fds, "bcnf") == (frozenset({"A.zip"}), "A.city", "A.street")
    assert violation(t, fds, "3nf") is None
    assert not_in(c, [zip_city], "bcnf") == ["A"] and not_in(c, [zip_city]) == []
    new, info = repair(c, [zip_city])  # BCNF would lose street, city -> zip
    assert info["repaired to 3NF"] == 1 and new == c


def test_a_column_moves_to_the_table_its_left_side_references() -> None:
    c = contract({"Order": ["order_id", "customer_id", "customer_name"],
                  "Customer": ["customer_id", "name"]},
                 {"Order": ["order_id"], "Customer": ["customer_id"]},
                 [fk("Order", "customer_id", "Customer", "customer_id")])  # fmt: skip
    new, info = repair(c, [FD(table="Order", lhs=["customer_id"], rhs=["customer_name"])])
    assert info["repaired to BCNF"] == 1
    assert cols_of(new, "Order") == ["order_id", "customer_id"]
    assert cols_of(new, "Customer") == ["customer_id", "name"]  # customer_name = name
    assert {a.table for a in new.attributes} == {"Order", "Customer"}  # no new table
    assert info["FDs lost by the repair"] == 0


def test_a_new_table_only_when_nothing_is_referenced() -> None:
    c = contract({"voter": ["voter_id", "address", "district_id"]}, {"voter": ["voter_id"]})
    f = FD(table="voter", lhs=["address"], rhs=["district_id"])
    new, info = repair(c, [f])
    assert info["repaired to BCNF"] == 1 and info["tables not in 3NF after"] == 0
    assert cols_of(new, "voter") == ["voter_id", "address"]
    assert cols_of(new, "voter_address") == ["address", "district_id"]
    assert fk("voter", "address", "voter_address", "address") in new.inclusions
    assert info["FDs lost by the repair"] == 0


def test_two_references_to_one_table_and_a_self_reference_stay() -> None:
    c = contract({"Match": ["id", "home", "away", "after"], "Team": ["tid"]},
                 {"Match": ["id"], "Team": ["tid"]},
                 [fk("Match", "home", "Team", "tid"), fk("Match", "away", "Team", "tid"),
                  fk("Match", "after", "Match", "id")])  # fmt: skip
    new, info = repair(c, [])
    assert new == c and info["tables not in BCNF before"] == 0


def test_preserved_counts_an_fd_that_a_split_loses() -> None:
    c = contract({"A": ["street", "city", "zip"]}, {"A": ["street", "city"]})
    fds = table_fds(c, [FD(table="A", lhs=["zip"], rhs=["city"])])["A"]
    lost = [frozenset({"A.zip", "A.city"}), frozenset({"A.zip", "A.street"})]
    assert preserved(lost, fds) == len(fds) - 1


def test_z3_check_gives_the_witness_of_the_enumeration_on_random_tables() -> None:
    import random

    from t2s.nf_check import violation_enum

    rng = random.Random(95)
    for _ in range(150):
        cols = [f"T.c{i}" for i in range(rng.randint(2, 6))]
        fds = [
            (
                frozenset(rng.sample(cols, rng.randint(1, 2))),
                frozenset(rng.sample(cols, rng.randint(1, 2))),
            )
            for _ in range(rng.randint(0, 4))
        ]
        fds.append((frozenset(rng.sample(cols, rng.randint(1, len(cols)))), frozenset(cols)))
        for form in ("bcnf", "3nf"):
            assert violation(frozenset(cols), fds, form) == violation_enum(
                frozenset(cols), fds, form
            ), (cols, fds, form)


def test_z3_check_is_exact_on_a_table_too_large_for_the_enumeration() -> None:
    from t2s.nf_check import MAX, is_prime, smt, violation_enum

    cols = frozenset(f"T.c{i:02}" for i in range(MAX + 2))
    key = (frozenset({"T.c00", "T.c01"}), cols)
    back = (frozenset({"T.c02"}), frozenset({"T.c01"}))  # c01 is prime: 3NF holds, BCNF not
    assert is_prime("T.c01", cols, [key, back]) and not is_prime("T.c03", cols, [key, back])
    assert violation(cols, [key, back], "bcnf") == (frozenset({"T.c02"}), "T.c01", "T.c00")
    assert violation(cols, [key, back], "3nf") is None
    assert violation_enum(cols, [key, back], "3nf") is not None  # the old check was wrong here
    assert "(check-sat)" in smt(cols, [key, back], "3nf")
