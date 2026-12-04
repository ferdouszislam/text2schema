from pathlib import Path

import pytest

from t2s.data import rschema
from t2s.ddl import canonical_type, parse_ddl, parse_ddl_lenient, to_ddl
from t2s.errors import DDLParseError
from t2s.model import Inclusion, Key, NotNull

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_round_trip_on_gold_fixture() -> None:
    for item in rschema.load(FIXTURE):
        s = item.gold_schema
        assert parse_ddl(to_ddl(s)) == s


def test_constraints_at_column_and_table_level() -> None:
    s = parse_ddl(
        """
        CREATE TABLE d (id INT PRIMARY KEY, name VARCHAR(20) NOT NULL UNIQUE, born DATETIME);
        CREATE TABLE e (a INT, b INT REFERENCES d, ok BOOLEAN, pay DECIMAL(8,2),
          PRIMARY KEY (a, b), UNIQUE (ok), FOREIGN KEY (a) REFERENCES d (id));
        """
    )
    d, e = s.tables
    assert d.keys == [
        Key(table="d", attrs=["id"], primary=True),
        Key(table="d", attrs=["name"], primary=False),
    ]
    assert d.not_nulls == [NotNull(table="d", attr="name")]
    assert [a.dtype for a in d.attributes] == ["int", "text", "date"]
    assert [a.dtype for a in e.attributes] == ["int", "int", "bool", "real"]
    assert e.inclusions[0] == Inclusion(
        from_table="e", from_attrs=["b"], to_table="d", to_attrs=["id"]
    )
    assert e.keys[0].attrs == ["a", "b"]
    assert parse_ddl(to_ddl(s)) == s


def test_errors() -> None:
    with pytest.raises(DDLParseError):
        parse_ddl("SELECT 1")
    with pytest.raises(DDLParseError):
        parse_ddl("CREATE TABLE t (a INT, FOREIGN KEY (a) REFERENCES nope (x))")
    with pytest.raises(DDLParseError):
        parse_ddl("CREATE TABLE t (a INT, PRIMARY KEY (b))")
    with pytest.raises(DDLParseError):
        parse_ddl("CREATE TABLE t (a INT")


def test_lenient_drops_and_reports() -> None:
    s, dropped = parse_ddl_lenient(
        "CREATE TABLE t (a INT, PRIMARY KEY (b), FOREIGN KEY (a) REFERENCES nope (x))"
    )
    assert s.tables[0].keys == [] and s.tables[0].inclusions == []
    assert len(dropped) == 2


def test_types_and_dialect() -> None:
    assert canonical_type(None) == "text"
    s = parse_ddl("CREATE TABLE t (a BLOB, b INT PRIMARY KEY)")
    assert s.tables[0].attributes[0].dtype == "text"
    assert "CREATE TABLE" in to_ddl(s, dialect="postgres")


def test_native_sqlite_types() -> None:
    s = parse_ddl("CREATE TABLE e (id INT PRIMARY KEY, born DATE, ok BOOLEAN, pay REAL, n TEXT);")
    native = to_ddl(s, native=True)
    assert "DATE" not in native and "BOOLEAN" not in native
    assert native.count("INTEGER") == 2 and native.count("TEXT") == 2
    assert parse_ddl(to_ddl(s)) == s
