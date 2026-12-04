from t2s.baselines.bernstein import (
    candidate_key,
    closure,
    from_contract,
    minimal_cover,
    relations,
    synthesize,
)
from t2s.model import FD, Attribute


def fs(*a: str) -> frozenset[str]:
    return frozenset(a)


def test_textbook_example() -> None:
    # Silberschatz, Korth, Sudarshan, Database System Concepts, 3NF synthesis example:
    # cust_banker_branch(customer_id, employee_id, branch_name, type).
    c, e, b, t = "r.customer_id", "r.employee_id", "r.branch_name", "r.type"
    fds = [(fs(c, e), fs(b, t)), (fs(e), fs(b)), (fs(c, b), fs(e))]
    assert set(minimal_cover(fds)) == {(fs(c, e), fs(t)), (fs(e), fs(b)), (fs(c, b), fs(e))}
    rels = {attrs for attrs, _ in relations(fs(c, e, b, t), fds)}
    assert rels == {fs(c, e, t), fs(c, b, e)}


def test_chain_and_key_relation() -> None:
    a, b, c, d = "r.a", "r.b", "r.c", "r.d"
    fds = [(fs(a), fs(b)), (fs(b), fs(c))]
    rels = relations(fs(a, b, c, d), fds)
    assert {r[0] for r in rels} == {fs(a, b), fs(b, c), fs(a, d)}
    assert candidate_key(fs(a, b, c, d), fds) == fs(a, d)
    assert closure(fs(a), fds) == fs(a, b, c)


def test_synthesize_schema_with_foreign_keys() -> None:
    attrs = [Attribute(table="r", name=n, dtype="int") for n in ("emp", "dept", "mgr")]
    sch = synthesize(attrs, [(fs("r.emp"), fs("r.dept")), (fs("r.dept"), fs("r.mgr"))])
    by_key = {t.keys[0].attrs[0]: t for t in sch.tables}
    assert set(by_key) == {"emp", "dept"}
    emp = by_key["emp"]
    assert [i.to_table for i in emp.inclusions] == [by_key["dept"].name]
    sch.as_contract()


def test_repeated_given_names_are_numbered() -> None:
    attrs = [Attribute(table="r", name=n, dtype="int") for n in ("a", "b", "c", "d")]
    fds = [(fs("r.a"), fs("r.b")), (fs("r.c"), fs("r.d"))]
    sch = synthesize(attrs, fds, {fs("r.a"): "Map", fs("r.c"): "Map"})
    names = [t.name for t in sch.tables]
    assert len(set(names)) == len(names) and {"Map", "Map_2"} <= set(names)
    sch.as_contract()


def test_no_fds_gives_one_all_key_relation() -> None:
    attrs = [Attribute(table="r", name=n, dtype="text") for n in ("x", "y")]
    sch = synthesize(attrs, [])
    assert len(sch.tables) == 1 and sch.tables[0].keys[0].attrs == ["x", "y"]


def test_from_contract_merges_fk_attributes() -> None:
    from t2s.ddl import parse_ddl
    from t2s.gold import gold_contract

    gold = parse_ddl(
        "CREATE TABLE Dept (id INTEGER PRIMARY KEY, name TEXT);"
        "CREATE TABLE Emp (eid INTEGER PRIMARY KEY, dept INTEGER REFERENCES Dept (id), zip INTEGER,"
        " city TEXT)"
    )
    c = gold_contract(gold)
    c = c.model_copy(update={"fds": [FD(table="Emp", lhs=["zip"], rhs=["city"])]})
    sch = from_contract(c)
    names = {t.name for t in sch.tables}
    assert {"Dept", "Emp"} <= names and len(sch.tables) == 3
    emp = next(t for t in sch.tables if t.name == "Emp")
    assert "id" in {a.name for a in emp.attributes} and "city" not in {
        a.name for a in emp.attributes
    }
    assert {i.to_table for i in emp.inclusions} == {
        "Dept",
        next(n for n in names - {"Dept", "Emp"}),
    }


def test_c4_plus_applies_not_nulls_and_records_drops() -> None:
    from t2s.baselines.bernstein import from_contract_plus
    from t2s.eval.sqlite_check import ddl_error
    from t2s.model import Contract, Inclusion, Key, NotNull

    attrs = [Attribute(table="Dept", name=n, dtype="int") for n in ("id", "name")]
    attrs += [Attribute(table="Emp", name=n, dtype="int") for n in ("eid", "dept", "city")]
    c = Contract(
        attributes=attrs,
        keys=[
            Key(table="Dept", attrs=["id"], primary=True),
            Key(table="Emp", attrs=["eid"], primary=True),
        ],
        inclusions=[
            Inclusion(from_table="Emp", from_attrs=["dept"], to_table="Dept", to_attrs=["id"]),
            Inclusion(from_table="Dept", from_attrs=["name"], to_table="Emp", to_attrs=["city"]),
        ],
        not_nulls=[NotNull(table="Emp", attr="dept"), NotNull(table="Dept", attr="name")],
        source="llm",
    )
    sch, notes = from_contract_plus(c)
    t = {x.name: x for x in sch.tables}
    assert [(i.from_table, i.to_table) for i in t["Emp"].inclusions] == [("Emp", "Dept")]
    nn = {(n.table, n.attr) for x in sch.tables for n in x.not_nulls}
    assert ("Emp", "id") in nn  # Emp.dept merged with Dept.id, so the column is named id
    assert len(notes) == 1 and "Dept['name'] -> Emp['city']" in notes[0]
    assert ddl_error(sch) is None
    assert from_contract_plus(c) == (sch, notes)  # deterministic
