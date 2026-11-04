from pathlib import Path

import pytest
import z3

from t2s.data import rschema
from t2s.ddl import parse_ddl
from t2s.gold import gold_contract
from t2s.model import FD, Schema
from t2s.verify.check import check

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_gold_schema_passes_its_gold_contract() -> None:
    for item in rschema.load(FIXTURE):
        result = check(item.gold_schema, gold_contract(item.gold_schema), k=3)
        assert result.violations == [] and result.passed and result.bound_k == 3


def test_dropped_key_gives_one_too_weak() -> None:
    item = rschema.load(FIXTURE)[0]
    gold = item.gold_schema
    tables = [t.model_copy(update={"keys": []}) if t.name == "Airplane" else t for t in gold.tables]
    result = check(Schema(tables=tables), gold_contract(gold), k=3)
    assert len(result.violations) == 1
    v = result.violations[0]
    assert v.direction == "too_weak" and v.constraint.table == "Airplane"  # type: ignore[union-attr]


def test_timeout_is_recorded_not_raised(monkeypatch: pytest.MonkeyPatch) -> None:
    item = rschema.load(FIXTURE)[0]

    class Unknown(z3.Solver):  # type: ignore[misc]
        def check(self, *a: object) -> z3.CheckSatResult:
            return z3.unknown

    monkeypatch.setattr(z3, "SolverFor", lambda logic, ctx=None: Unknown(ctx=ctx))
    result = check(item.gold_schema, gold_contract(item.gold_schema), k=2)
    assert result.timeouts > 0 and not result.passed


def test_check_is_thread_safe() -> None:
    from concurrent.futures import ThreadPoolExecutor

    schema = parse_ddl("CREATE TABLE t (a INT, b INT, PRIMARY KEY (a));")
    contract = schema.as_contract()
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda _: check(schema, contract, 3).passed, range(200)))
    assert all(results)


def _no_keys(s: Schema) -> Schema:
    return Schema(tables=[t.model_copy(update={"keys": [], "not_nulls": []}) for t in s.tables])


def test_counterexamples_do_not_depend_on_earlier_checks() -> None:
    items = rschema.load(FIXTURE)
    gold = items[0].gold_schema
    first = check(_no_keys(gold), gold_contract(gold), 3).violations
    for it in items[1:]:
        g = it.gold_schema
        check(_no_keys(g), gold_contract(g), 3)
        check(g, gold_contract(_no_keys(g)), 3)
    assert check(_no_keys(gold), gold_contract(gold), 3).violations == first


def test_empty_fd_side_and_k1_use_the_check_context() -> None:
    schema = parse_ddl("CREATE TABLE t (a INT, b INT);")
    contract = schema.as_contract().model_copy(update={"fds": [FD(table="t", lhs=[], rhs=["a"])]})
    assert check(schema, contract, 1).violations == []
    assert len(check(schema, contract, 2).violations) == 1


CHAIN = """
CREATE TABLE a (id INT, PRIMARY KEY (id));
CREATE TABLE b (id INT, a_id INT NOT NULL, PRIMARY KEY (id), FOREIGN KEY (a_id) REFERENCES a(id));
CREATE TABLE c (id INT, b_id INT NOT NULL, PRIMARY KEY (id), FOREIGN KEY (b_id) REFERENCES b(id));
"""


def test_three_table_chain_witnesses_fit_k2() -> None:
    """Q7: at K = 2, both directions find a witness along an a <- b <- c chain."""
    contract = parse_ddl(CHAIN).as_contract()
    no_fk = parse_ddl(CHAIN.replace(", FOREIGN KEY (b_id) REFERENCES b(id)", ""))
    weak = check(no_fk, contract, 2).violations
    assert [(v.direction, type(v.constraint).__name__) for v in weak] == [("too_weak", "Inclusion")]
    extra = parse_ddl(CHAIN.replace("b_id INT NOT NULL,", "b_id INT NOT NULL UNIQUE,"))
    strong = check(extra, contract, 2).violations
    assert [(v.direction, type(v.constraint).__name__) for v in strong] == [("too_strong", "Key")]
    rows = strong[0].instance.rows
    assert rows["c"][0]["b_id"] == rows["c"][1]["b_id"] != -1  # two c rows share one b parent


def test_no_aligned_attributes_passes() -> None:
    from t2s.model import Contract
    from t2s.verify.check import check_contracts

    empty = Contract(source="gold", attributes=[])
    assert check_contracts(empty, empty, 3, 10.0).passed
