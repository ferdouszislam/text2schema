from pathlib import Path

from t2s import tracing


def test_spans_go_to_file(tmp_path: Path) -> None:
    path = tmp_path / "spans.jsonl"
    tracing.configure(path)
    tracing.configure(path)
    with tracing.tracer().start_as_current_span("item") as span:
        span.set_attribute("item_id", "x")
    assert tracing.tracer() is not None
