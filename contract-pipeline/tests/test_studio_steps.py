"""Tests of the studio data functions (t2s.dashboard.steps). No LLM calls."""

from pathlib import Path

from t2s.dashboard import steps
from t2s.ddl import parse_ddl
from t2s.verify.check import check

SCHEMA = parse_ddl("""
CREATE TABLE customer (customer_id INT PRIMARY KEY, name TEXT);
CREATE TABLE orders (order_id INT PRIMARY KEY, customer_id INT,
  FOREIGN KEY (customer_id) REFERENCES customer(customer_id));
""")


def test_a_removed_rule_gives_one_counterexample() -> None:
    spec = SCHEMA.as_contract()
    assert all(q.instance is None for q in steps.queries(spec, spec, check(SCHEMA, spec, 3)))
    fk = SCHEMA.tables[1].inclusions[0]
    weak = steps.without(SCHEMA, fk)
    bad = [q for q in steps.queries(weak.as_contract(), spec, check(weak, spec, 3)) if q.instance]
    assert [(q.direction, q.rule) for q in bad] == [("too_weak", fk)]
    assert steps.clause(fk, SCHEMA).startswith("FOREIGN KEY")
    assert steps.clause(fk, weak).startswith("No SQL")
    assert "customer_id" in steps.smt(fk, 3) and "orders" in steps.diagram(SCHEMA)


def test_verdict_and_grade_file(tmp_path: Path) -> None:
    assert steps.verdict(["CONV", "GOLD"]) == "correct"
    assert steps.verdict(["MISS", "CONV"]) == "one model error"
    assert steps.verdict(["MISS", ""]) == "not graded"
    path = tmp_path / "g.jsonl"
    steps.save_grade("a", {"verdict": "correct"}, path)
    steps.save_grade("a", {"verdict": "model errors"}, path)
    assert steps.load_grades(path)["a"]["verdict"] == "model errors"
