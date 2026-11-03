"""Structured JSON logging with structlog (brief section 2.2)."""

import logging
import os
import sys
from collections.abc import MutableMapping
from pathlib import Path
from typing import Any, TextIO

import structlog

REQUIRED = ("run_id", "item_id", "round", "module")
MASK = "***"
_SECRET_ENV = ("ALEPH_API_KEY",)


def _mask_value(value: Any, secrets: list[str]) -> Any:
    if isinstance(value, str):
        for s in secrets:
            value = value.replace(s, MASK)
    return value


def mask_secrets(
    _logger: Any, _name: str, event: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    """Replace each secret value in the event with a mask.

    Args:
        _logger: Not used.
        _name: Not used.
        event: The log event.

    Returns:
        The event with all secret values masked.
    """
    secrets = [v for k in _SECRET_ENV if (v := os.environ.get(k))]
    if not secrets:
        return event
    return {k: _mask_value(v, secrets) for k, v in event.items()}


def _fill_required(
    _logger: Any, _name: str, event: MutableMapping[str, Any]
) -> MutableMapping[str, Any]:
    for key in REQUIRED:
        event.setdefault(key, None)
    return event


def configure(level: str = "info", path: Path | None = None) -> None:
    """Configure structlog to write one JSON object per line.

    Args:
        level: The minimum log level.
        path: A file that also receives the log lines. None means stderr only.
    """
    streams: list[TextIO] = [sys.stderr]
    if path is not None:
        path.parent.mkdir(parents=True, exist_ok=True)
        streams.append(path.open("a", encoding="utf-8"))
    structlog.configure(
        processors=[
            structlog.contextvars.merge_contextvars,
            structlog.processors.add_log_level,
            structlog.processors.TimeStamper(fmt="iso"),
            _fill_required,
            mask_secrets,
            structlog.processors.JSONRenderer(),
        ],
        wrapper_class=structlog.make_filtering_bound_logger(
            logging.getLevelNamesMapping()[level.upper()]
        ),
        logger_factory=_TeeLoggerFactory(streams),
        cache_logger_on_first_use=False,
    )


class _TeeLogger:
    def __init__(self, streams: list[TextIO]) -> None:
        self._streams = streams

    def msg(self, message: str) -> None:
        for s in self._streams:
            s.write(message + "\n")
            s.flush()

    debug = info = warning = error = critical = msg


class _TeeLoggerFactory:
    def __init__(self, streams: list[TextIO]) -> None:
        self._streams = streams

    def __call__(self, *_args: Any) -> _TeeLogger:
        return _TeeLogger(self._streams)


def get(module: str) -> Any:
    """Return a logger bound to a module name.

    Args:
        module: The module name for the module field.

    Returns:
        A structlog bound logger.
    """
    return structlog.get_logger().bind(module=module)


def bind(**values: Any) -> None:
    """Bind context values such as run_id, item_id, and round to all later log lines."""
    structlog.contextvars.bind_contextvars(**values)
