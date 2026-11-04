import json
import sqlite3
from pathlib import Path
from typing import Any

from t2s.config import Settings, load_settings
from t2s.data.rschema import Item
from t2s.ddl import parse_ddl
from t2s.eval.summary import convergence
from t2s.model import CheckResult, ItemRecord, Round, RunRecord, Schema
from t2s.run import Runner, git_info, select_items, tune_ids

DDL = "CREATE TABLE t (a INTEGER PRIMARY KEY);"
ITEMS = [
    Item(item_id=f"i{n}", description="d", gold_ddl=DDL, gold_schema=parse_ddl(DDL))
    for n in range(5)
]


def _rec(item: Item, status: str, passed_at: int | None) -> ItemRecord:
    rounds = []
    for i in range(2):
        ok = passed_at is not None and i >= passed_at
        rounds.append(Round(index=i, prompt="p", prompt_version="v", request={}, response="r",
                            schema_out=item.gold_schema, tokens_in=1, tokens_out=2,
                            check=CheckResult(violations=[], solver_time_s=0.1, bound_k=3,
                                              timeouts=0 if ok else 1)))  # fmt: skip
    return ItemRecord(
        item_id=item.item_id, rounds=rounds, status=status, final_schema=item.gold_schema
    )


def _settings(tmp_path: Path, **kw: Any) -> Settings:
    return load_settings(**{"results_dir": tmp_path, "workers": 2, "run_id": "r1", **kw})


def test_run_writes_store_json_and_resumes(tmp_path: Path) -> None:
    calls: list[str] = []

    def fake(item: Item, s: Settings, client: Any) -> ItemRecord:
        calls.append(item.item_id)
        return _rec(item, "pass", 1)

    rec = Runner(_settings(tmp_path), client=None, refine_fn=fake).run(ITEMS[:3])  # type: ignore[arg-type]
    assert rec.metrics["pass_rate"] == 1.0 and rec.metrics["convergence"] == [0.0, 1.0]
    rec2 = Runner(_settings(tmp_path), client=None, refine_fn=fake).run(ITEMS)  # type: ignore[arg-type]
    assert sorted(calls) == sorted(i.item_id for i in ITEMS) and len(rec2.items) == 5
    db = sqlite3.connect(tmp_path / "runs.db")
    assert db.execute("SELECT COUNT(*) FROM items WHERE run_id='r1'").fetchone()[0] == 5
    assert db.execute("SELECT COUNT(*) FROM rounds").fetchone()[0] == 10
    loaded = RunRecord.model_validate_json((tmp_path / "r1.json").read_text())
    assert loaded.metrics["items_completed"] == 5
    assert json.loads((tmp_path / "r1.json").read_text())["git_hash"]


def test_failure_rate_stops_run(tmp_path: Path) -> None:
    def fake(item: Item, s: Settings, client: Any) -> ItemRecord:
        return _rec(item, "error", None)

    s = _settings(tmp_path, fail_stop_window=3, workers=1)
    runner = Runner(s, client=None, refine_fn=fake)  # type: ignore[arg-type]
    rec = runner.run(ITEMS)
    assert runner.stopped and len(rec.items) == 3


def test_helpers() -> None:
    assert len(git_info()[0]) >= 7
    s = load_settings(item_ids=["i1", "i3"], item_limit=1)
    assert [i.item_id for i in select_items(ITEMS, s)] == ["i1"]
    assert convergence([], 1) == [0.0, 0.0]


def test_resume_retries_error_items(tmp_path: Path) -> None:
    status = {"first": "error"}

    def fake(item: Item, s: Settings, client: Any) -> ItemRecord:
        return _rec(item, status["first"] if item.item_id == ITEMS[0].item_id else "pass", 1)

    s = _settings(tmp_path, fail_stop_window=100)
    Runner(s, client=None, refine_fn=fake).run(ITEMS[:2])  # type: ignore[arg-type]
    status["first"] = "pass"
    rec = Runner(s, client=None, refine_fn=fake).run(ITEMS[:2])  # type: ignore[arg-type]
    assert sorted(r.status for r in rec.items) == ["pass", "pass"]
    db = sqlite3.connect(tmp_path / "runs.db")
    assert db.execute("SELECT COUNT(*) FROM items WHERE status='error'").fetchone()[0] == 0


def test_tune_and_heldout_splits_are_disjoint_and_stable() -> None:
    ids = [f"i{n}" for n in range(50)]
    a, b = tune_ids(ids, 10, 1), tune_ids(list(reversed(ids)), 10, 1)
    assert a == b and len(a) == 10
    items = [
        Item(item_id=i, description="", gold_ddl="", gold_schema=Schema(tables=[])) for i in ids
    ]
    tune = select_items(items, load_settings(None, split="tune", split_size=10, split_seed=1))
    held = select_items(items, load_settings(None, split="heldout", split_size=10, split_seed=1))
    assert {i.item_id for i in tune} == a and len(held) == 40
    assert not a & {i.item_id for i in held}
