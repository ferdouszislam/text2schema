import os
from pathlib import Path

import pytest

from t2s.feedback import FAIL, hint, render, rule, table_text
from t2s.model import FD, Inclusion, Instance, Key, NotNull, Violation

GOLDEN = Path(__file__).parent / "fixtures" / "feedback"
INST = Instance(
    rows={
        "dept": [{"id": 1, "name": 7}, {"id": 1, "name": 8}],
        "emp": [{"id": 3, "dept_id": 9}, {"id": 4, "dept_id": -1}],
    }
)
VIOLATIONS = [
    Violation(
        direction="too_weak",
        constraint=Key(table="dept", attrs=["id"], primary=True),
        instance=INST,
    ),
    Violation(
        direction="too_weak",
        constraint=Inclusion(
            from_table="emp", from_attrs=["dept_id"], to_table="dept", to_attrs=["id"]
        ),
        instance=INST,
    ),
    Violation(
        direction="too_strong", constraint=NotNull(table="emp", attr="dept_id"), instance=INST
    ),
]


@pytest.mark.parametrize("level", ["F1", "F2", "F3"])
def test_golden(level: str) -> None:
    text = render(VIOLATIONS, level)  # type: ignore[arg-type]
    path = GOLDEN / f"{level}.txt"
    if os.environ.get("T2S_UPDATE_GOLDEN"):
        path.write_text(text + "\n")
    assert text + "\n" == path.read_text()


def test_rules_and_tables() -> None:
    assert render([], "F1") == FAIL
    assert "same (a, b)" in rule(FD(table="t", lhs=["a", "b"], rhs=["c"]))
    assert "non-NULL value of x" in rule(Key(table="t", attrs=["x"], primary=False))
    assert table_text(Instance(rows={}), "t") == "t: (no rows)"


def test_f1r_names_the_attempt_only() -> None:
    text = render([], "F1R", 3)
    assert text.startswith(FAIL) and "attempt 3" in text and "differs" in text


def test_hints_give_the_ddl_for_too_weak_only() -> None:
    text = render(VIOLATIONS, "F2", hints=True)
    assert "Fix: in dept, write PRIMARY KEY (id)." in text
    assert "write FOREIGN KEY (dept_id) REFERENCES dept (id)" in text
    assert text.count("Fix:") == 2
    assert render(VIOLATIONS, "F2") == render(VIOLATIONS, "F2", hints=False)
    assert "UNIQUE (x)" in hint(Key(table="t", attrs=["x"], primary=False))
    assert "PRIMARY KEY (a)" in hint(FD(table="t", lhs=["a"], rhs=["b"]))
    assert "NOT NULL" in hint(NotNull(table="t", attr="a"))
