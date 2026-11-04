"""Score a finished run against gold and write its results table (milestone M5)."""

import json
from pathlib import Path
from statistics import mean
from typing import Any

from t2s.align import Embed
from t2s.data.rschema import Item
from t2s.eval.metrics import metrics
from t2s.model import RunRecord

MATCH = ("table_f1", "table_acc", "attr_f1", "attr_acc", "pk_acc", "fk_acc", "type_acc", "coverage")


def _avg(rows: list[dict[str, Any]], group: str, key: str) -> float | None:
    vals = [r[group][key] for r in rows if group in r and r[group].get(key) is not None]
    return mean(vals) if vals else None


def _per_type(rows: list[dict[str, Any]], direction: str, total: str) -> dict[str, float]:
    out = {}
    for t in ("Key", "FD", "Inclusion", "NotNull"):
        hit = sum(r["contract"][direction].get(t, 0) for r in rows if "contract" in r)
        n = sum(r["contract"][total].get(t, 0) for r in rows if "contract" in r)
        if n:
            out[t] = hit / n
    return out


def _pass_rate(rows: list[dict[str, Any]], key: str) -> float | None:
    """Return the pass rate over all items. An item with an error or no schema fails (Q15)."""
    ok = [r["status"] != "error" and bool(r.get("contract", {}).get(key)) for r in rows]
    return mean(ok) if ok else None


def summarize(per_item: list[dict[str, Any]]) -> dict[str, Any]:
    """Aggregate per-item metrics into one results row.

    Rates per type are pooled: violated constraints over checked constraints, over all items.
    Pass rates are over all items; the other means are over the items with a schema.

    Args:
        per_item: The output of metrics() for each item.

    Returns:
        Means of the match metrics, contract rates, SQLite counts, extraction scores, and cost.
    """
    scored = [r for r in per_item if "match" in r]
    out: dict[str, Any] = {"items": len(per_item), "scored": len(scored)}
    out["match"] = {k: _avg(scored, "match", k) for k in MATCH}
    out["contract"] = {
        "gold_pass_rate": _pass_rate(per_item, "gold_pass"),
        "too_weak_rate": _avg(scored, "contract", "too_weak_rate"),
        "too_strong_rate": _avg(scored, "contract", "too_strong_rate"),
        "gold_pass_rate_no_nn": _pass_rate(per_item, "gold_pass_no_nn"),
        "gold_pass_rate_full": _pass_rate(per_item, "gold_pass_full"),
        "ddl_invalid": sum(bool(r["contract"].get("ddl_error")) for r in scored),
        "too_weak_rate_no_nn": _avg(scored, "contract", "too_weak_rate_no_nn"),
        "too_strong_rate_no_nn": _avg(scored, "contract", "too_strong_rate_no_nn"),
        "too_weak_by_type": _per_type(scored, "too_weak", "n_gold_checked"),
        "too_strong_by_type": _per_type(scored, "too_strong", "n_schema_checked"),
        "gold_dropped_mean": _avg(scored, "contract", "gold_dropped"),
    }
    out["sqlite"] = {
        "accepted_invalid": sum(r["contract"]["accepted_invalid"] for r in scored),
        "rejected_valid": sum(r["contract"]["rejected_valid"] for r in scored),
    }
    ext = [r for r in per_item if "extraction" in r]
    out["extraction"] = {
        k: _avg(ext, "extraction", k) for k in ("precision", "recall", "f1", "llm_fds")
    }
    out["cost"] = {
        k: _avg(per_item, "cost", k) for k in ("rounds", "tokens_in", "tokens_out", "time_s")
    }
    out["status"] = {
        s: sum(r["status"] == s for r in per_item) for s in {r["status"] for r in per_item}
    }
    return out


def score_run(record: RunRecord, items: list[Item], embed: Embed | None) -> dict[str, Any]:
    """Compute metrics for every item of a run and the aggregate row.

    Args:
        record: The run record.
        items: The gold items.
        embed: The embedding function for alignment.

    Returns:
        The run ID, its configuration, the aggregate row, and the per-item metrics.
    """
    gold = {i.item_id: i for i in items}
    k = int(record.config.get("bound_k", 3))
    timeout = float(record.config.get("solver_timeout_s", 10.0))
    per_item = []
    for rec in record.items:
        m = metrics(rec, gold[rec.item_id], k, timeout, embed)
        per_item.append({"item_id": rec.item_id, **m})
    return {
        "run_id": record.run_id,
        "configuration": record.config.get("configuration"),
        "feedback_level": record.config.get("feedback_level"),
        "model": record.config.get("model"),
        "git_hash": record.git_hash,
        "tag": record.tag,
        "summary": summarize(per_item),
        "items": per_item,
    }


def write_scores(scores: dict[str, Any], results_dir: Path) -> Path:
    """Write the scores to results/summaries/<run_id>.scores.json and return the path."""
    path = results_dir / "summaries" / f"{scores['run_id']}.scores.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(scores, indent=1))
    return path
