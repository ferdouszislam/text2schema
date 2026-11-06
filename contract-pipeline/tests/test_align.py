from pathlib import Path

from t2s.align import align, lcs_score, match_names, normalize, project_with_drops, restrict
from t2s.data import rschema
from t2s.ddl import parse_ddl
from t2s.gold import gold_contract
from t2s.model import Inclusion, Key

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_self_alignment_gives_all_pairs() -> None:
    for item in rschema.load(FIXTURE):
        s = item.gold_schema
        a = align(s, s)
        assert a.extra == [] and a.missing == []
        assert a.pairs == sorted((q, q) for q in (x.qname for x in s.attributes()))


def test_normalize_and_lcs() -> None:
    assert normalize("FlightNumber") == normalize("flight_id") == "flight id"
    assert normalize("Maintenance_Records") == "maintenance"
    assert normalize("Categories") == "category"
    assert lcs_score("order", "order item") == 1.0
    assert lcs_score("", "x") == 0.0


def test_stages_prefer_exact_then_lexical_then_embedding() -> None:
    vec = {"client": [1.0, 0.0], "customer": [0.9, 0.1], "price": [0.0, 1.0]}

    def embed(texts: list[str]) -> list[list[float]]:
        return [vec.get(t, [-1.0, -1.0]) for t in texts]

    pairs = match_names(["Order", "OrderItem", "Client"], ["Order", "Customer", "Price"], embed)
    assert ("Order", "Order") in pairs and ("Client", "Customer") in pairs
    assert ("OrderItem", "Price") not in pairs
    assert match_names(["Client"], ["Customer"]) == []


def test_project_renames_and_drops() -> None:
    gold = parse_ddl(
        "CREATE TABLE Dept (id INT PRIMARY KEY, name TEXT NOT NULL);"
        "CREATE TABLE Emp (eid INT PRIMARY KEY, dept INT NOT NULL, mgr INT,"
        " FOREIGN KEY (dept) REFERENCES Dept (id))"
    )
    gen = parse_ddl(
        "CREATE TABLE Departments (dept_id INT PRIMARY KEY, name TEXT);"
        "CREATE TABLE Employee (eid INT PRIMARY KEY, dept INT)"
    )
    a = align(gen, gold)
    assert ("Departments.name", "Dept.name") in a.pairs and "Emp.mgr" in a.missing
    c, drops = project_with_drops(gold_contract(gold), a, gen)
    assert Key(table="Employee", attrs=["eid"], primary=True) in c.keys
    assert all(isinstance(x, Inclusion) for x in c.inclusions)
    assert {at.qname for at in c.attributes} == {p[0] for p in a.pairs}
    assert drops == [] or all("missing" in d for d in drops)


def test_restrict_drops_unmatched() -> None:
    s = parse_ddl("CREATE TABLE t (a INT PRIMARY KEY, b INT NOT NULL, UNIQUE (a, b))")
    c, drops = restrict(s.as_contract(), {"t.a"})
    assert c.keys == [Key(table="t", attrs=["a"], primary=True)] and c.not_nulls == []
    assert len(drops) == 2


def test_content_stage_pairs_tables_by_their_columns() -> None:
    gen = parse_ddl("CREATE TABLE attractions (name TEXT, address TEXT, opening_hours TEXT);")
    gold = parse_ddl("CREATE TABLE Scenic_Spot (Name TEXT, Address TEXT, Opening_Hours TEXT);")
    assert align(gen, gold).missing != []
    assert align(gen, gold, content=True).missing == []
