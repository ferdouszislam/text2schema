"""Run-level metrics from item records: pass rate, rounds, convergence, violations, cost."""

from collections import Counter
from typing import Any

from t2s.model import ItemRecord


def convergence(records: list[ItemRecord], max_index: int) -> list[float]:
    """Return the pass rate after each round index.

    An item that passed at round r counts as passed at every index from r on.

    Args:
        records: The item records.
        max_index: The last round index to report.

    Returns:
        One pass rate per round index from 0 to max_index.
    """
    n = max(len(records), 1)
    first_pass = [
        next((r.index for r in rec.rounds if r.check is not None and r.check.passed), None)
        for rec in records
    ]
    return [sum(p is not None and p <= i for p in first_pass) / n for i in range(max_index + 1)]


def run_metrics(records: list[ItemRecord], total: int) -> dict[str, Any]:
    """Return the summary metrics of a run.

    Args:
        records: The completed item records.
        total: The number of items that the run selected.

    Returns:
        A JSON-safe dict.
    """
    n = len(records)
    status = Counter(r.status for r in records)
    final = [v for r in records if r.final_check for v in r.final_check.violations]
    calls = [x for r in records for x in [*r.rounds, *([r.extraction] if r.extraction else [])]]
    max_index = max((len(r.rounds) - 1 for r in records), default=0)
    return {
        "items_selected": total,
        "items_completed": n,
        "status": dict(status),
        "pass_rate": status["pass"] / n if n else 0.0,
        "mean_rounds": sum(len(r.rounds) for r in records) / n if n else 0.0,
        "convergence": convergence(records, max_index),
        "final_violations": dict(
            Counter(f"{v.direction}:{type(v.constraint).__name__}" for v in final)
        ),
        "tokens_in": sum(c.tokens_in for c in calls),
        "tokens_out": sum(c.tokens_out for c in calls),
        "solver_time_s": sum(
            r.check.solver_time_s for rec in records for r in rec.rounds if r.check
        ),
        "duration_s_sum": sum(r.duration_s for r in records),
    }
