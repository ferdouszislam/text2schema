from pathlib import Path

from t2s.data import rschema
from t2s.ddl import parse_ddl
from t2s.eval.metrics import metrics
from t2s.eval.sqlite_check import accepts, as_schema, ddl_error, sqlite_check
from t2s.gold import gold_contract
from t2s.model import Inclusion, Instance, ItemRecord, Schema
from t2s.verify.check import check

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_gold_against_itself_is_perfect() -> None:
    for item in rschema.load(FIXTURE):
        llm = gold_contract(item.gold_schema).model_copy(update={"source": "llm"})
        rec = ItemRecord(
            item_id=item.item_id, rounds=[], final_schema=item.gold_schema, contract=llm
        )
        m = metrics(rec, item)
        assert m["match"]["table_f1"] == 1.0 and m["match"]["attr_f1"] == 1.0
        assert m["match"]["coverage"] == 1.0
        assert m["match"]["pk_acc"] == m["match"]["fk_acc"] == m["match"]["type_acc"] == 1.0
        assert m["contract"]["gold_pass"] and m["contract"]["too_weak"] == {}
        assert m["contract"]["gold_pass_full"] and m["contract"]["ddl_error"] is None
        assert m["extraction"]["recall"] == 1.0 and m["extraction"]["precision"] == 1.0


def test_missing_table_and_wrong_key() -> None:
    item = rschema.load(FIXTURE)[0]
    gen = parse_ddl(
        "CREATE TABLE Airplane (Airplane_Number INTEGER, Model TEXT, Passenger_Capacity INTEGER);"
    )
    m = metrics(ItemRecord(item_id="x", rounds=[], final_schema=gen), item)
    assert 0 < m["match"]["table_f1"] < 1 and m["match"]["pk_acc"] < 1
    assert m["contract"]["too_weak"] == {"Key": 1} and m["contract"]["accepted_invalid"] == 1
    assert "extraction" not in m
    assert not m["contract"]["gold_pass_full"]


def test_ddl_error_finds_fk_to_non_key() -> None:
    ok = parse_ddl("CREATE TABLE d (id INTEGER PRIMARY KEY, n TEXT);")
    bad = parse_ddl(
        "CREATE TABLE d (id INTEGER PRIMARY KEY, n TEXT);"
        "CREATE TABLE e (id INTEGER PRIMARY KEY, n TEXT REFERENCES d (n));"
    )
    assert ddl_error(ok) is None
    assert "foreign key mismatch" in (ddl_error(bad) or "")


def test_schema_that_does_not_build_fails_gold() -> None:
    item = rschema.load(FIXTURE)[0]
    gen = item.gold_schema.model_copy(deep=True)
    flight = next(t for t in gen.tables if t.name == "Flight")
    flight.inclusions[0] = Inclusion(
        from_table="Flight", from_attrs=["Airplane_Number"], to_table="Airplane", to_attrs=["Model"]
    )
    m = metrics(ItemRecord(item_id="x", rounds=[], final_schema=gen), item)
    assert "foreign key mismatch" in m["contract"]["ddl_error"]
    assert not m["contract"]["gold_pass_no_nn"] and not m["contract"]["gold_pass_full"]


def test_sqlite_check_directions() -> None:
    s = parse_ddl(
        "CREATE TABLE d (id INTEGER PRIMARY KEY);"
        "CREATE TABLE e (id INTEGER PRIMARY KEY, d_id INTEGER NOT NULL REFERENCES d (id));"
    )
    weaker = Schema(tables=[s.tables[0], s.tables[1].model_copy(update={"inclusions": []})])
    contract = gold_contract(s).model_copy(update={"not_nulls": []})
    res = check(weaker, contract, k=2)
    assert {v.direction for v in res.violations} == {"too_weak", "too_strong"}
    assert sqlite_check(weaker, res.violations) == (1, 1)
    assert not accepts(s, Instance(rows={"d": [{"id": 1}], "e": [{"id": 1, "d_id": 9}]}))
    assert accepts(s, Instance(rows={"e": [{"id": 1, "d_id": 1}], "d": [{"id": 1}]}))
    assert [t.name for t in as_schema(contract).tables] == ["d", "e"]
