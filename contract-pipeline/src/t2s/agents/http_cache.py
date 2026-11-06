"""HTTP-level cache and call log for agent frameworks (LangGraph and PydanticAI steps).

The frameworks build their own requests, so the cache key is the request body itself: the
URL path plus the canonical JSON body. Same request, same answer, zero calls on a rerun. The
API key is in a header, never in the body, so it is never part of a key, a file, or a row.
Every call, cached or not, adds one row to llm_calls in runs.db.
"""

import hashlib
import json
import time
from pathlib import Path
from typing import Any

import httpx2 as httpx
import openai

from t2s import store
from t2s.config import Settings

PURPOSE_HEADER = "x-t2s-purpose"


def body_key(path: str, body: bytes) -> str:
    """Return the cache key of a request: a hash of its path and canonical JSON body."""
    data = json.loads(body) if body else {}
    text = path + "\n" + json.dumps(data, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(text.encode()).hexdigest()


class CachingTransport(httpx.AsyncBaseTransport):
    """Serve a request from the cache directory, else forward it and keep a 200 answer.

    Args:
        inner: The transport that sends requests over the network.
        cache_dir: The directory for cache files.
        ctx: The run store position for the call log. None writes no rows.
    """

    def __init__(
        self, inner: httpx.AsyncBaseTransport, cache_dir: Path, ctx: store.Context | None
    ) -> None:
        self.inner = inner
        self.cache_dir = cache_dir
        self.ctx = ctx
        cache_dir.mkdir(parents=True, exist_ok=True)

    async def handle_async_request(self, request: httpx.Request) -> httpx.Response:
        """Return the cached response, or the network response after caching it."""
        purpose = request.headers.get(PURPOSE_HEADER, "agent")
        body = await request.aread()
        path = self.cache_dir / f"http-{body_key(request.url.path, body)}.json"
        start = time.monotonic()
        if path.exists():
            content, cached = path.read_bytes(), True
        else:
            resp = await self.inner.handle_async_request(request)
            content, cached = await resp.aread(), False
            if resp.status_code != 200:
                return httpx.Response(resp.status_code, headers=resp.headers, content=content)
            path.write_bytes(content)
        self._log(purpose, body, content, cached, time.monotonic() - start)
        return httpx.Response(
            200, headers={"content-type": "application/json"}, content=content, request=request
        )

    def _log(self, purpose: str, body: bytes, content: bytes, cached: bool, secs: float) -> None:
        if self.ctx is None:
            return
        req: dict[str, Any] = json.loads(body) if body else {}
        usage = json.loads(content).get("usage") or {}
        params = {k: v for k, v in req.items() if k not in ("messages", "tools")}
        row = {"run_id": self.ctx.run_id, "git_hash": self.ctx.git_hash,
               "item_id": self.ctx.item_id, "round": self.ctx.round, "purpose": purpose,
               "model": req.get("model"), "prompt_version": "agent", "cached": int(cached),
               "outcome": "ok", "latency_s": secs, "tokens_in": usage.get("prompt_tokens", 0),
               "tokens_out": usage.get("completion_tokens", 0), "retries": 0,
               "request_json": json.dumps(params)}  # fmt: skip
        self.ctx.store.insert("llm_calls", row)


def openai_client(s: Settings, purpose: str) -> openai.AsyncOpenAI:
    """Return an AsyncOpenAI client whose requests go through the cache and the call log.

    Args:
        s: The settings: base URL, API key, cache directory, timeout.
        purpose: The label for the call log rows, for example edit.
    """
    transport = CachingTransport(httpx.AsyncHTTPTransport(), s.cache_dir, store.current.get())
    return openai.AsyncOpenAI(
        api_key=s.require_api_key(), base_url=s.base_url, max_retries=s.max_retries,
        timeout=s.llm_timeout_s, default_headers={PURPOSE_HEADER: purpose},
        http_client=httpx.AsyncClient(transport=transport),
    )  # fmt: skip
