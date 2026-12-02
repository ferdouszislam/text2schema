from pathlib import Path

import pytest

from t2s.data import rschema
from t2s.errors import DataError
from t2s.gold import gold_contract, merge_manual_fds
from t2s.model import FD

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_gold_contract_matches_schema_both_ways() -> None:
    # Hand-encoded check for M1: each side holds exactly the other's constraints.
    for item in rschema.load(FIXTURE):
        c = gold_contract(item.gold_schema)
        s = item.gold_schema.as_contract()
        assert c.source == "gold" and c.fds == []
        assert all(x in s.constraints() for x in c.constraints())
        assert all(x in c.constraints() for x in s.constraints())


def test_merge_manual_fds(tmp_path: Path) -> None:
    item = rschema.load(FIXTURE)[0]
    c = gold_contract(item.gold_schema)
    p = tmp_path / "fds.yaml"
    p.write_text("- {table: Flight, lhs: [Flight_Number], rhs: [Origin]}\n" * 2)
    merged = merge_manual_fds(c, p)
    assert merged.fds == [FD(table="Flight", lhs=["Flight_Number"], rhs=["Origin"])]
    p.write_text("- {table: Flight, lhs: [Nope], rhs: [Origin]}\n")
    with pytest.raises(DataError):
        merge_manual_fds(c, p)
    with pytest.raises(DataError):
        merge_manual_fds(c, tmp_path / "missing.yaml")
