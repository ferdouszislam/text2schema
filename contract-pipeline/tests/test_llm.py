from pathlib import Path
from types import SimpleNamespace
from typing import Any

import httpx2 as httpx
import openai
import pytest

from t2s.config import Settings, load_settings
from t2s.errors import ConfigError, LLMCapacityError, LLMError, LLMTimeoutError
from t2s.llm import LLMClient, cache_key, load_prompt

_REQ = httpx.Request("POST", "http://x/v1/chat/completions")


def _status(code: int, err: str, headers: dict[str, str] | None = None) -> openai.APIStatusError:
    resp = httpx.Response(code, request=_REQ, headers=headers or {})
    body = {"error": {"code": err}}
    if code == 429:
        return openai.RateLimitError(err, response=resp, body=body)
    if code >= 500:
        return openai.InternalServerError(err, response=resp, body=body)
    return openai.BadRequestError(err, response=resp, body=body)


def _ok(text: str = "CREATE TABLE t (a INT);") -> Any:
    msg = SimpleNamespace(content=text)
    usage = SimpleNamespace(prompt_tokens=7, completion_tokens=3)
    return SimpleNamespace(choices=[SimpleNamespace(message=msg)], usage=usage)


class FakeTransport:
    def __init__(self, script: list[Any]) -> None:
        self.script = script
        self.calls: list[dict[str, Any]] = []
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))
        self.embeddings = SimpleNamespace(create=self.embed)

    def embed(self, **kw: Any) -> Any:
        self.calls.append(kw)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return SimpleNamespace(
            data=[SimpleNamespace(embedding=[float(len(t))]) for t in kw["input"]]
        )

    def create(self, **kw: Any) -> Any:
        self.calls.append(kw)
        item = self.script.pop(0)
        if isinstance(item, Exception):
            raise item
        return item


def _client(
    tmp_path: Path, script: list[Any], **kw: Any
) -> tuple[LLMClient, FakeTransport, list[float]]:
    s: Settings = load_settings(cache_dir=tmp_path / "cache", **kw)
    t = FakeTransport(script)
    waits: list[float] = []
    return LLMClient(s, transport=t, sleep=waits.append), t, waits


def test_cache_makes_zero_calls_on_rerun(tmp_path: Path) -> None:
    c, t, _ = _client(tmp_path, [_ok()])
    first = c.complete("p", "v1", "schema")
    second = c.complete("p", "v1", "schema")
    assert len(t.calls) == 1 and second.cached and second.content == first.content
    assert t.calls[0]["temperature"] == 0.0 and t.calls[0]["seed"] == 664
    assert cache_key("m", "v1", "p") != cache_key("m", "v2", "p")


def test_contract_reasoning_applies_to_contract_calls_only(tmp_path: Path) -> None:
    c, t, _ = _client(tmp_path, [_ok(), _ok()], contract_reasoning="medium")
    c.complete("p", "v1", "schema")
    c.complete("p", "v1", "contract")
    assert t.calls[0]["reasoning_effort"] == "none"
    assert t.calls[1]["reasoning_effort"] == "medium"


def test_judge_reasoning_is_part_of_the_cache_key(tmp_path: Path) -> None:
    c, t, _ = _client(tmp_path, [_ok(), _ok()], judge_model="j", judge_reasoning="high")
    c.complete("p", "v1", "judge")
    c.s = c.s.model_copy(update={"judge_reasoning": "medium"})
    c.complete("p", "v1", "judge")
    assert len(t.calls) == 2 and t.calls[1]["reasoning_effort"] == "medium"


def test_contract_structured_sends_json_schema(tmp_path: Path) -> None:
    c, t, _ = _client(tmp_path, [_ok()], contract_structured=True)
    c.complete("p", "v1", "contract")
    schema = t.calls[0]["response_format"]["json_schema"]["schema"]
    assert "keys" in schema["properties"] and "source" not in schema["properties"]


def test_transient_errors_retry_with_backoff(tmp_path: Path) -> None:
    c, _, waits = _client(tmp_path, [_status(429, "rate"), _status(500, "x"), _ok()])
    r = c.complete("p", "v1", "schema")
    assert r.retries == 2 and waits == [2.0, 4.0]


def test_retry_limit(tmp_path: Path) -> None:
    c, _, _ = _client(tmp_path, [_status(429, "rate")] * 3, max_retries=2)
    with pytest.raises(LLMError, match="retry limit"):
        c.complete("p", "v1", "schema")


def test_cold_start_waits_retry_after(tmp_path: Path) -> None:
    cold = _status(503, "model_scaled_to_zero", {"retry-after": "60"})
    c, _, waits = _client(tmp_path, [cold, _ok()])
    assert c.complete("p", "v1", "schema").retries == 0 and waits == [60.0]


def test_cold_start_limit(tmp_path: Path) -> None:
    cold = _status(503, "model_scaled_to_zero", {"retry-after": "600"})
    c, _, _ = _client(tmp_path, [cold, cold])
    with pytest.raises(LLMError, match="scaled to zero"):
        c.complete("p", "v1", "schema")


def test_capacity_does_not_retry(tmp_path: Path) -> None:
    c, t, waits = _client(tmp_path, [_status(503, "insufficient_capacity")])
    with pytest.raises(LLMCapacityError):
        c.complete("p", "v1", "schema")
    assert len(t.calls) == 1 and waits == []


def test_bad_request_and_timeout(tmp_path: Path) -> None:
    c, _, _ = _client(tmp_path, [_status(400, "bad")])
    with pytest.raises(LLMError, match="status 400"):
        c.complete("p", "v1", "schema")
    timeouts = [openai.APITimeoutError(_REQ)] * 2
    c2, _, _ = _client(tmp_path, timeouts, max_retries=1)
    with pytest.raises(LLMTimeoutError):
        c2.complete("q", "v1", "schema")


def test_connection_error_and_empty_response(tmp_path: Path) -> None:
    empty = SimpleNamespace(choices=[], usage=None)
    c, _, _ = _client(tmp_path, [openai.APIConnectionError(request=_REQ), empty])
    with pytest.raises(LLMError, match="no message content"):
        c.complete("p", "v1", "schema")


def test_load_prompt(tmp_path: Path) -> None:
    p = tmp_path / "x.txt"
    p.write_text("schema-v1\nWrite DDL for {description}\n")
    assert load_prompt(p) == ("schema-v1", "Write DDL for {description}\n")
    with pytest.raises(LLMError):
        load_prompt(tmp_path / "missing.txt")


def test_real_client_needs_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("ALEPH_API_KEY", raising=False)
    c = LLMClient(load_settings(cache_dir=tmp_path))
    with pytest.raises(ConfigError):
        c.complete("p", "v1", "schema")


def test_embed_caches_per_text(tmp_path: Path) -> None:
    c, t, _ = _client(tmp_path, ["ok", "ok"])
    assert c.embed(["ab", "abc"]) == [[2.0], [3.0]]
    assert c.embed(["abc", "abcd", "ab"]) == [[3.0], [4.0], [2.0]]
    assert [call["input"] for call in t.calls] == [["ab", "abc"], ["abcd"]]


def test_embed_error(tmp_path: Path) -> None:
    c, _, _ = _client(tmp_path, [_status(400, "bad")])
    with pytest.raises(LLMError, match="embedding"):
        c.embed(["x"])


def test_embed_retries_rate_limit(tmp_path: Path) -> None:
    c, t, waits = _client(tmp_path, [_status(429, "rate"), "ok"])
    assert c.embed(["ab"]) == [[2.0]]
    assert len(t.calls) == 2 and len(waits) == 1


def test_samples_have_own_cache_entry_temperature_and_seed(tmp_path: Path) -> None:
    c, t, _ = _client(tmp_path, [_ok("a"), _ok("b"), _ok("c")])
    assert c.complete("p", "v1", "rules").content == "a"
    assert c.complete("p", "v1", "rules", sample=1).content == "b"
    assert c.complete("p", "v1", "rules", sample=2).content == "c"
    assert c.complete("p", "v1", "rules", sample=1).cached
    assert [k["temperature"] for k in t.calls] == [0.0, 0.7, 0.7]
    assert [k["seed"] for k in t.calls] == [664, 665, 666]
