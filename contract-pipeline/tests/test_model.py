from pathlib import Path

import pytest
from pydantic import ValidationError

from t2s.model import FD, Attribute, Contract, Inclusion, Key, NotNull, RunRecord, constraint_refs

FIXTURE = Path(__file__).parent / "fixtures" / "run_record.json"


def test_round_trip() -> None:
    raw = FIXTURE.read_text()
    rec = RunRecord.model_validate_json(raw)
    assert RunRecord.model_validate_json(rec.model_dump_json()) == rec
    assert isinstance(rec.items[0].contract.fds[0], FD)  # type: ignore[union-attr]
    assert isinstance(rec.items[0].final_check.violations[0].constraint, FD)  # type: ignore[union-attr]


def test_union_keeps_constraint_type() -> None:
    rec = RunRecord.model_validate_json(FIXTURE.read_text())
    contract = rec.items[0].contract
    assert contract is not None
    kinds = {type(c) for c in contract.constraints()}
    assert kinds == {Key, FD, Inclusion, NotNull}


def test_unknown_attribute_rejected() -> None:
    attrs = [Attribute(table="t", name="a", dtype="int")]
    with pytest.raises(ValidationError):
        Contract(attributes=attrs, keys=[Key(table="t", attrs=["b"], primary=True)], source="gold")


def test_inclusion_lengths_must_match() -> None:
    with pytest.raises(ValidationError):
        Inclusion(from_table="a", from_attrs=["x", "y"], to_table="b", to_attrs=["x"])


def test_refs_and_pass() -> None:
    inc = Inclusion(from_table="a", from_attrs=["x"], to_table="b", to_attrs=["y"])
    assert constraint_refs(inc) == ["a.x", "b.y"]
    rec = RunRecord.model_validate_json(FIXTURE.read_text())
    assert rec.items[0].final_check is not None
    assert not rec.items[0].final_check.passed
