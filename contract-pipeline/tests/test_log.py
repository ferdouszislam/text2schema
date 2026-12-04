import json
from pathlib import Path

import pytest

from t2s import log


def test_json_lines_with_required_fields_and_mask(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("ALEPH_API_KEY", "sk-secret-xyz")
    path = tmp_path / "log.jsonl"
    log.configure("debug", path)
    log.bind(run_id="r1", item_id="i1", round=0)
    log.get("test").warning("retry", detail="key=sk-secret-xyz")
    line = json.loads(path.read_text().strip().splitlines()[-1])
    assert line["run_id"] == "r1" and line["module"] == "test" and line["event"] == "retry"
    assert "sk-secret-xyz" not in path.read_text()
    assert line["detail"] == "key=***"


def test_level_filter(tmp_path: Path) -> None:
    path = tmp_path / "log.jsonl"
    log.configure("warning", path)
    log.get("test").info("hidden")
    assert not path.exists() or "hidden" not in path.read_text()
