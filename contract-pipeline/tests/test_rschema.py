import json
from pathlib import Path

import pytest

from t2s.data import rschema
from t2s.ddl import parse_ddl, to_ddl
from t2s.errors import DataError

FIXTURE = Path(__file__).parent / "fixtures" / "rschema_3.jsonl"


def test_fixture_items_parse() -> None:
    items = rschema.load(FIXTURE)
    assert len(items) == 3
    by_id = {i.item_id[-4:]: i for i in items}
    assert {t.name for t in by_id["a78b"].gold_schema.tables} >= {"Airplane", "Crew", "Flight"}
    assert any("patient's" in s for s in by_id["a99a"].issues)
    assert "patient_s_treatment_information" in by_id["a99a"].gold_ddl
    assert any("Device_ID" in s for s in by_id["a7aa"].issues)


def test_save_and_read(tmp_path: Path) -> None:
    items = rschema.load(FIXTURE)
    out = tmp_path / "p.jsonl"
    rschema.save(items, out)
    assert rschema.read_processed(out) == items
    with pytest.raises(DataError, match="t2s prepare"):
        rschema.read_processed(tmp_path / "none.jsonl")


def test_bad_records(tmp_path: Path) -> None:
    with pytest.raises(DataError):
        rschema.parse_item({"id": "x"})
    with pytest.raises(DataError):
        rschema.parse_item({"id": "x", "question": "q", "answer": "SELECT 1"})
    p = tmp_path / "bad.jsonl"
    p.write_text("{not json\n")
    with pytest.raises(DataError):
        rschema.load(p)
    with pytest.raises(DataError):
        rschema.load(tmp_path / "missing.jsonl")


def test_download_uses_existing_file(tmp_path: Path) -> None:
    (tmp_path / rschema.RAW_NAME).write_text(json.dumps({}))
    assert rschema.download(tmp_path) == tmp_path / rschema.RAW_NAME


@pytest.mark.skipif(
    not Path("data/raw/rschema/annotation_ddl.jsonl").exists(), reason="full RSchema not on disk"
)
def test_full_dataset_loads() -> None:
    items = rschema.load(Path("data/raw/rschema/annotation_ddl.jsonl"))
    assert len(items) == rschema.EXPECTED_COUNT
    for item in items:
        assert parse_ddl(to_ddl(item.gold_schema)) == item.gold_schema, item.item_id
