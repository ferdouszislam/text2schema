from t2s.ddl import parse_ddl
from t2s.eval.contract_score import score_contract
from t2s.model import FD, Attribute, Contract, Key

GOLD = parse_ddl("CREATE TABLE users (user_id INTEGER PRIMARY KEY, email TEXT, name TEXT);")
ATTRS = [Attribute(table="users", name=n, dtype=t)
         for n, t in (("user_id", "int"), ("email", "text"), ("name", "text"))]  # fmt: skip
KEY = Key(table="users", attrs=["user_id"], primary=True)


def test_equal_contract_passes() -> None:
    s = score_contract(Contract(attributes=ATTRS, keys=[KEY], source="llm"), GOLD, None)
    assert s.passed and s.graded == 1.0 and s.score == 1.0 and s.feedback().startswith("Correct")


def test_fd_that_implies_a_key_is_an_extra_rule() -> None:
    fd = FD(table="users", lhs=["email"], rhs=["user_id"])
    s = score_contract(Contract(attributes=ATTRS, keys=[KEY], fds=[fd], source="llm"), GOLD, None)
    assert not s.passed and len(s.extra) == 1 and not s.missing and s.graded < 1.0
    assert "Extra rule" in s.feedback()


def test_missing_key_and_missing_column() -> None:
    s = score_contract(Contract(attributes=ATTRS[:2], source="llm"), GOLD, None)
    assert s.missing and s.unmatched == ["users.name"] and s.coverage < 1.0
