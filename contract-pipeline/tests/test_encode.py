import z3

from t2s.model import FD, Attribute, Contract, Inclusion, Key, NotNull
from t2s.verify.check import check_contracts
from t2s.verify.encode import NULL, encode

ATTRS = [
    Attribute(table="dept", name="id", dtype="int"),
    Attribute(table="dept", name="code", dtype="text"),
    Attribute(table="emp", name="id", dtype="int"),
    Attribute(table="emp", name="dept_id", dtype="int"),
    Attribute(table="emp", name="zip", dtype="int"),
    Attribute(table="emp", name="city", dtype="int"),
]
KEY = Key(table="dept", attrs=["id"], primary=True)
FD_ = FD(table="emp", lhs=["zip"], rhs=["city"])
INC = Inclusion(from_table="emp", from_attrs=["dept_id"], to_table="dept", to_attrs=["id"])
NN = NotNull(table="emp", attr="dept_id")
C = Contract(
    attributes=ATTRS, keys=[KEY], fds=[FD_], inclusions=[INC], not_nulls=[NN], source="manual"
)


def _without(c: object) -> Contract:
    return Contract(
        attributes=ATTRS,
        keys=[x for x in C.keys if x != c],
        fds=[x for x in C.fds if x != c],
        inclusions=[x for x in C.inclusions if x != c],
        not_nulls=[x for x in C.not_nulls if x != c],
        source="manual",
    )


def test_one_violation_per_type_negates_only_that_constraint() -> None:
    for dropped in C.constraints():
        result = check_contracts(_without(dropped), C, k=3, timeout_s=10)
        assert [v.constraint for v in result.violations] == [dropped]
        assert result.violations[0].direction == "too_weak"


def _value(enc_formula: z3.BoolRef, rows: dict[str, list[int]]) -> bool:
    s = z3.Solver()
    s.add(enc_formula)
    for q, vals in rows.items():
        for i, v in enumerate(vals):
            s.add(z3.Int(f"{q}#{i}") == v)
    return bool(s.check() == z3.sat)


class _Lookup:
    def __init__(self, formulas: list[tuple[object, z3.BoolRef]]) -> None:
        self.formulas = formulas

    def __getitem__(self, c: object) -> z3.BoolRef:
        return next(f for x, f in self.formulas if x == c)


def test_formulas_on_concrete_rows() -> None:
    enc = encode(C, k=2)
    f = _Lookup(enc.formulas)  # type: ignore[arg-type]
    good = {"dept.id": [1, 2], "dept.code": [5, 5], "emp.id": [1, 2],
            "emp.dept_id": [1, 2], "emp.zip": [7, 8], "emp.city": [3, 3]}  # fmt: skip
    assert _value(enc.formula(), good)
    assert not _value(f[KEY], {**good, "dept.id": [1, 1]})
    assert not _value(f[KEY], {**good, "dept.id": [NULL, 2]})
    assert not _value(f[FD_], {**good, "emp.zip": [7, 7], "emp.city": [3, 4]})
    assert not _value(f[INC], {**good, "emp.dept_id": [1, 9]})
    assert _value(f[INC], {**good, "emp.dept_id": [1, NULL]})
    assert not _value(f[NN], {**good, "emp.dept_id": [1, NULL]})


def test_unique_allows_two_nulls_like_sql() -> None:
    uq = Key(table="dept", attrs=["code"], primary=False)
    c = Contract(attributes=ATTRS, keys=[uq], source="manual")
    f = _Lookup(encode(c, k=2).formulas)[uq]  # type: ignore[arg-type]
    assert _value(f, {"dept.code": [NULL, NULL]})
    assert not _value(f, {"dept.code": [4, 4]})


def test_too_strong_direction() -> None:
    result = check_contracts(C, _without(NN), k=3, timeout_s=10)
    assert [(v.direction, v.constraint) for v in result.violations] == [("too_strong", NN)]
    inst = result.violations[0].instance
    assert any(r["dept_id"] == NULL for r in inst.rows["emp"])
