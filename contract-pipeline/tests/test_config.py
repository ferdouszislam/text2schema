from pathlib import Path

import pytest

from t2s.config import load_settings
from t2s.errors import ConfigError


def test_yaml_and_overrides(tmp_path: Path) -> None:
    p = tmp_path / "c.yaml"
    p.write_text("name: c2\nbound_k: 2\n")
    s = load_settings(p, max_rounds=3)
    assert (s.name, s.bound_k, s.max_rounds) == ("c2", 2, 3)


def test_unknown_key_fails(tmp_path: Path) -> None:
    p = tmp_path / "c.yaml"
    p.write_text("bogus: 1\n")
    with pytest.raises(ConfigError):
        load_settings(p)


def test_missing_file_fails(tmp_path: Path) -> None:
    with pytest.raises(ConfigError):
        load_settings(tmp_path / "none.yaml")


def test_key_from_env_and_never_dumped(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("ALEPH_API_KEY", "sk-test-123")
    s = load_settings()
    assert s.require_api_key() == "sk-test-123"
    assert "sk-test-123" not in str(s.public_dump())
    assert "sk-test-123" not in repr(s)


def test_missing_key_names_env_script(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ALEPH_API_KEY", raising=False)
    with pytest.raises(ConfigError, match=r"scripts/env\.sh"):
        load_settings().require_api_key()
