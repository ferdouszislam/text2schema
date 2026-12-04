from t2s.ddl import parse_ddl
from t2s.eval.rschema_metric import Names, lcs, pair, plain, rschema_scores

PLAIN = Names(lambda _: set(), lambda a, b: 0.0)
SYN = Names(lambda a: {"customer"} if a == "client" else set(), lambda a, b: 0.0)
GOLD = parse_ddl("""
CREATE TABLE customer (customer_id INT PRIMARY KEY, name TEXT);
CREATE TABLE orders (order_id INT PRIMARY KEY, customer_id INT, total REAL,
  FOREIGN KEY (customer_id) REFERENCES customer(customer_id));
""")


def test_names_match_by_synonym_and_by_common_substring() -> None:
    assert plain("CustomerID") == "customer_id"
    assert lcs("ordertotal", "xordertotal") == 10
    assert pair(["client", "OrderTotal"], ["customer", "order_totals"], SYN) == {
        "customer": "client", "order_totals": "OrderTotal"}  # fmt: skip
    assert pair(["client"], ["customer"], PLAIN) == {}


def test_gold_scores_one_on_every_metric() -> None:
    assert set(rschema_scores(GOLD, GOLD, PLAIN).values()) == {1.0}


def test_a_missing_column_and_a_missing_key_lower_the_right_metrics() -> None:
    pred = parse_ddl("""
CREATE TABLE customer (customer_id INT PRIMARY KEY, name TEXT);
CREATE TABLE orders (order_id INT PRIMARY KEY, customer_id INT);
""")
    s = rschema_scores(pred, GOLD, PLAIN)
    assert s["table_acc"] == 1.0 and s["pk_acc"] == 1.0
    assert s["attr_acc"] == 0.0 and s["fk_acc"] == 0.0
    assert s["pk_tab"] == 1.0 and s["pk_any"] == 1.0 and s["fk_tab"] == 0.5
    assert abs(s["attr_f1"] - (1 + 0.8) / 2) < 1e-9


def test_a_wrong_type_and_no_schema() -> None:
    pred = parse_ddl("""
CREATE TABLE customer (customer_id TEXT PRIMARY KEY, name TEXT);
CREATE TABLE orders (order_id INT PRIMARY KEY, customer_id INT, total REAL,
  FOREIGN KEY (customer_id) REFERENCES customer(customer_id));
""")
    assert rschema_scores(pred, GOLD, PLAIN)["dt_acc"] == 4 / 5
    assert set(rschema_scores(None, GOLD, PLAIN).values()) == {0.0}
