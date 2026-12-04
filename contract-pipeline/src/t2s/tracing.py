"""OpenTelemetry spans for items, rounds, LLM calls, and solver queries."""

import os
from pathlib import Path

from opentelemetry import trace
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import (
    ConsoleSpanExporter,
    SimpleSpanProcessor,
    SpanExporter,
)

_provider: TracerProvider | None = None


def configure(path: Path) -> None:
    """Configure the tracer provider once.

    Spans go to the OTLP collector when OTEL_EXPORTER_OTLP_ENDPOINT is set.
    Otherwise spans go to a local file as JSON.

    Args:
        path: The file for spans when no collector is set.
    """
    global _provider
    if _provider is not None:
        return
    exporter: SpanExporter
    if os.environ.get("OTEL_EXPORTER_OTLP_ENDPOINT"):
        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter

        exporter = OTLPSpanExporter()
    else:
        path.parent.mkdir(parents=True, exist_ok=True)
        exporter = ConsoleSpanExporter(out=path.open("a", encoding="utf-8"))
    _provider = TracerProvider()
    _provider.add_span_processor(SimpleSpanProcessor(exporter))
    trace.set_tracer_provider(_provider)


def tracer() -> trace.Tracer:
    """Return the t2s tracer."""
    return trace.get_tracer("t2s")
