"""LLM client for the Aleph gateway, with a disk cache and retries (brief sections 2.1, 2.3)."""

import hashlib
import json
import time
from collections.abc import Callable
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import openai

from t2s import log, store, tracing
from t2s.config import Settings
from t2s.errors import LLMCapacityError, LLMError, LLMResponseError, LLMTimeoutError

_log = log.get("llm")
_TRANSIENT = (openai.RateLimitError, openai.APIConnectionError, openai.InternalServerError)


@dataclass
class LLMResponse:
    """One completion and its cost."""

    content: str
    tokens_in: int
    tokens_out: int
    latency_s: float = 0.0
    cached: bool = False
    retries: int = 0
    request: dict[str, Any] = field(default_factory=dict)


def cache_key(model: str, prompt_version: str, prompt: str) -> str:
    """Return the cache key: the SHA-256 of model, prompt version, and prompt text."""
    raw = json.dumps([model, prompt_version, prompt])
    return hashlib.sha256(raw.encode()).hexdigest()


def _error_code(e: openai.APIStatusError) -> str:
    body = e.body if isinstance(e.body, dict) else {}
    err = body.get("error", body)
    code = err.get("code") if isinstance(err, dict) else None
    return str(code or e.message or "")


def contract_response_format() -> dict[str, Any]:
    """Return the JSON-schema response format of a contract, without the source field."""
    from t2s.model import Contract

    schema = Contract.model_json_schema()
    schema["properties"].pop("source")
    schema["required"] = [r for r in schema.get("required", []) if r != "source"]
    return {"type": "json_schema", "json_schema": {"name": "contract", "schema": schema}}


class LLMClient:
    """Send prompts to an OpenAI-compatible endpoint. Cache every response on disk."""

    def __init__(
        self,
        settings: Settings,
        transport: Any | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:
        """Make a client.

        Args:
            settings: The run settings.
            transport: An object with chat.completions.create. None makes an openai client.
            sleep: The wait function. Tests replace it.

        Raises:
            ConfigError: No transport is given and the API key is not set.
        """
        self.s = settings
        self._sleep = sleep
        self._transport = transport
        self.cache_dir = settings.cache_dir
        self.cache_dir.mkdir(parents=True, exist_ok=True)

    def _client(self) -> Any:
        if self._transport is None:
            self._transport = openai.OpenAI(
                api_key=self.s.require_api_key(), base_url=self.s.base_url, max_retries=0
            )
        return self._transport

    def request_params(self) -> dict[str, Any]:
        """Return the request parameters that every call sends, except the messages."""
        params: dict[str, Any] = {
            "model": self.s.model,
            "temperature": self.s.temperature,
            "max_tokens": self.s.max_tokens,
            "timeout": self.s.llm_timeout_s,
        }
        if self.s.seed is not None:
            params["seed"] = self.s.seed
        if self.s.reasoning_effort is not None:
            params["reasoning_effort"] = self.s.reasoning_effort
        return params

    def complete(
        self, prompt: str, prompt_version: str, purpose: str, sample: int = 0
    ) -> LLMResponse:
        """Return the completion for a prompt, from the cache when possible.

        Sample 0 is the normal call. A sample above 0 is one more independent answer to the
        same prompt: it uses vote_temperature, seed plus sample, and its own cache entry.

        Args:
            prompt: The full prompt text.
            prompt_version: The version line of the prompt file.
            purpose: A short label for the call, for example schema or contract.
            sample: The sample number, for self-consistency votes.

        Returns:
            The response text and its token counts.

        Raises:
            LLMTimeoutError: The call timed out on every attempt.
            LLMCapacityError: The gateway has no capacity for the model.
            LLMError: The call failed for another reason.
        """
        params = self.request_params()
        if purpose == "contract" and self.s.contract_reasoning is not None:
            params["reasoning_effort"] = self.s.contract_reasoning
            prompt_version = f"{prompt_version}#r-{self.s.contract_reasoning}"
        if purpose == "contract" and self.s.contract_structured:
            params["response_format"] = contract_response_format()
            prompt_version = f"{prompt_version}#js"
        if purpose in ("judge", "reflect") and self.s.judge_model is not None:
            params["model"] = self.s.judge_model
            params["reasoning_effort"] = self.s.judge_reasoning
            if self.s.judge_reasoning != "low":  # "low" keys stay as before (T55 fix)
                prompt_version = f"{prompt_version}#r-{self.s.judge_reasoning}"
        if sample:
            params["temperature"] = self.s.vote_temperature
            params["seed"] = (self.s.seed or 0) + sample
            prompt_version = f"{prompt_version}#s{sample}"
        path = self.cache_dir / f"{cache_key(params['model'], prompt_version, prompt)}.json"
        with tracing.tracer().start_as_current_span("llm_call") as span:
            if path.exists():
                resp = LLMResponse(**json.loads(path.read_text()), cached=True, request=params)
            else:
                try:
                    resp = self._call_with_retries(prompt, params)
                except LLMError as e:
                    failed = LLMResponse("", 0, 0, request=params)
                    self._record(failed, purpose, prompt_version, type(e).__name__)
                    raise
                cached = {"content": resp.content, "tokens_in": resp.tokens_in}
                path.write_text(json.dumps({**cached, "tokens_out": resp.tokens_out}))
            span.set_attributes(
                {
                    "model": self.s.model,
                    "prompt_version": prompt_version,
                    "tokens_in": resp.tokens_in,
                    "tokens_out": resp.tokens_out,
                    "latency_s": resp.latency_s,
                    "cached": resp.cached,
                }
            )
        self._record(resp, purpose, prompt_version, "ok")
        return resp

    def embed(self, texts: list[str]) -> list[list[float]]:
        """Return one embedding per text, from the cache when possible.

        Args:
            texts: The texts to embed.

        Returns:
            The vectors in input order.

        Raises:
            LLMError: The call fails.
        """
        model = self.s.embed_model
        paths = [self.cache_dir / f"emb-{cache_key(model, 'embed', t)}.json" for t in texts]
        todo = sorted({t for t, p in zip(texts, paths, strict=True) if not p.exists()})
        if todo:
            for t, vec in zip(todo, self._embed_call(model, todo), strict=True):
                (self.cache_dir / f"emb-{cache_key(model, 'embed', t)}.json").write_text(
                    json.dumps(vec)
                )
        return [json.loads(p.read_text()) for p in paths]

    def _embed_call(self, model: str, texts: list[str]) -> list[list[float]]:
        retries = 0
        while True:
            try:
                out = self._client().embeddings.create(
                    model=model, input=texts, timeout=self.s.llm_timeout_s
                )
                return [list(d.embedding) for d in out.data]
            except _TRANSIENT as e:
                retries = self._backoff(retries, e)
            except openai.OpenAIError as e:
                raise LLMError(f"embedding call failed: {type(e).__name__}") from e

    def _record(self, resp: LLMResponse, purpose: str, version: str, outcome: str) -> None:
        row = asdict(resp)
        row.pop("content")
        row["request_json"] = row.pop("request")
        store.record(
            "llm_calls",
            {
                "purpose": purpose,
                "model": self.s.model,
                "prompt_version": version,
                "outcome": outcome,
                **row,
            },
        )

    def _call_with_retries(self, prompt: str, params: dict[str, Any]) -> LLMResponse:
        retries = 0
        cold_waited = 0.0
        while True:
            try:
                resp = self._call_once(prompt, params)
                resp.retries = retries
                return resp
            except openai.APIStatusError as e:
                code = _error_code(e)
                if e.status_code == 503 and "insufficient_capacity" in code:
                    _log.warning("llm_capacity", code="insufficient_capacity")
                    raise LLMCapacityError("503 insufficient_capacity") from e
                if e.status_code == 503 and "model_scaled_to_zero" in code:
                    cold_waited = self._wait_cold(e, cold_waited)
                    continue
                if not isinstance(e, _TRANSIENT):
                    raise LLMError(f"status {e.status_code}: {code}") from e
                retries = self._backoff(retries, e)
            except openai.APITimeoutError as e:
                if retries >= self.s.max_retries:
                    raise LLMTimeoutError(f"timeout after {retries} retries") from e
                retries = self._backoff(retries, e)
            except openai.APIConnectionError as e:
                retries = self._backoff(retries, e)

    def _wait_cold(self, e: openai.APIStatusError, waited: float) -> float:
        wait = float(e.response.headers.get("retry-after", "30"))
        if waited + wait > self.s.cold_start_max_wait_s:
            raise LLMError("model stayed scaled to zero past the wait limit") from e
        _log.warning("llm_cold_start", code="model_scaled_to_zero", wait_s=wait)
        self._sleep(wait)
        return waited + wait

    def _backoff(self, retries: int, e: Exception) -> int:
        if retries >= self.s.max_retries:
            raise LLMError(f"retry limit reached: {type(e).__name__}") from e
        wait = self.s.backoff_base_s * 2**retries
        _log.warning("llm_retry", attempt=retries + 1, wait_s=wait, error=type(e).__name__)
        self._sleep(wait)
        return retries + 1

    def _call_once(self, prompt: str, params: dict[str, Any]) -> LLMResponse:
        start = time.monotonic()
        out = self._client().chat.completions.create(
            messages=[{"role": "user", "content": prompt}], **params
        )
        latency = time.monotonic() - start
        if not out.choices or out.choices[0].message.content is None:
            raise LLMResponseError("response has no message content")
        usage = out.usage
        return LLMResponse(
            content=out.choices[0].message.content,
            tokens_in=usage.prompt_tokens if usage else 0,
            tokens_out=usage.completion_tokens if usage else 0,
            latency_s=latency,
            request=params,
        )


def load_prompt(path: Path) -> tuple[str, str]:
    """Read a prompt file. The first line is the version string.

    Args:
        path: The prompt file.

    Returns:
        The version and the template text.

    Raises:
        LLMError: The file cannot be read.
    """
    try:
        version, _, body = path.read_text().partition("\n")
    except OSError as e:
        raise LLMError(f"cannot read prompt {path}: {e}") from e
    return version.strip(), body
