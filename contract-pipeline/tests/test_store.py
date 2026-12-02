from pathlib import Path

import pytest

from t2s import store
from t2s.store import Context, RunStore, StoreError


def test_insert_resume_and_record(tmp_path: Path) -> None:
    db = RunStore(tmp_path / "runs.db")
    db.insert("runs", {"run_id": "r1", "git_hash": "h", "config_json": {"a": 1}})
    token = store.current.set(Context(db, "r1", "h", "i1", 0))
    store.record("llm_calls", {"purpose": "schema", "tokens_in": 5})
    store.current.reset(token)
    store.record("llm_calls", {"purpose": "ignored"})
    assert db.done_items("r1") == set()
    db.clear_partial("r1")
    assert db.conn.execute("SELECT COUNT(*) FROM llm_calls").fetchone()[0] == 0
    db.insert("items", {"run_id": "r1", "git_hash": "h", "item_id": "i1"}, replace=True)
    assert db.done_items("r1") == {"i1"}


def test_bad_table(tmp_path: Path) -> None:
    db = RunStore(tmp_path / "runs.db")
    with pytest.raises(StoreError):
        db.insert("nope", {"a": 1})
    with pytest.raises(StoreError):
        db.insert("runs", {"no_such_column": 1})
