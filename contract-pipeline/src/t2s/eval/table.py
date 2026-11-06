"""Results table across runs and paired tests between runs (milestone M5, paper Table 1)."""

import json
import math
from pathlib import Path
from typing import Any

COLUMNS = ("config", "items", "status", "convergence", "table_f1", "attr_f1", "pk_acc",
           "fk_acc", "type_acc", "coverage", "gold_pass", "gold_pass_no_nn", "gold_pass_full",
           "ddl_invalid", "too_weak_no_nn", "too_strong_no_nn", "sqlite_ai_rv", "extraction_p_r",
           "rounds", "tokens")  # fmt: skip

MATCH_KEYS = ("table_f1", "attr_f1", "pk_acc", "fk_acc", "type_acc", "coverage")


def _f(x: Any) -> str:
    return "-" if x is None else f"{x:.3f}" if isinstance(x, float) else str(x)


def row(label: str, scores: dict[str, Any], record: dict[str, Any]) -> dict[str, str]:
    """Return one table row from a scores file and its run record.

    Args:
        label: The row name, for example C2-F3.
        scores: The content of results/summaries/<run_id>.scores.json.
        record: The content of results/<run_id>.json.

    Returns:
        One string per column in COLUMNS.
    """
    s = scores["summary"]
    m, c, e, k = s["match"], s["contract"], s["extraction"], s["cost"]
    conv = record["metrics"].get("convergence") or []
    p_r = f"{e['precision']:.2f}/{e['recall']:.2f}" if e.get("precision") is not None else "-"
    return {
        "config": label, "items": str(s["items"]),
        "status": " ".join(f"{n} {s['status'][n]}" for n in sorted(s["status"])),
        "convergence": " ".join(f"{x:.2f}" for x in conv) or "-",
        **{key: _f(m[key]) for key in MATCH_KEYS},
        "gold_pass": _f(c["gold_pass_rate"]), "gold_pass_no_nn": _f(c["gold_pass_rate_no_nn"]),
        "gold_pass_full": _f(c.get("gold_pass_rate_full")),
        "ddl_invalid": _f(c.get("ddl_invalid")),
        "too_weak_no_nn": _f(c["too_weak_rate_no_nn"]),
        "too_strong_no_nn": _f(c["too_strong_rate_no_nn"]),
        "sqlite_ai_rv": f"{s['sqlite']['accepted_invalid']}/{s['sqlite']['rejected_valid']}",
        "extraction_p_r": p_r, "rounds": _f(k["rounds"]),
        "tokens": str(round((k["tokens_in"] or 0) + (k["tokens_out"] or 0))),
    }  # fmt: skip


def markdown(rows: list[dict[str, str]]) -> str:
    """Return the rows as a Markdown table."""
    lines = ["| " + " | ".join(COLUMNS) + " |", "|" + "---|" * len(COLUMNS)]
    lines += ["| " + " | ".join(r[c] for c in COLUMNS) + " |" for r in rows]
    return "\n".join(lines) + "\n"


def mcnemar(a: dict[str, bool], b: dict[str, bool]) -> tuple[int, int, float]:
    """Return the exact two-sided McNemar test on the items that both runs have.

    Args:
        a: Pass or fail per item ID, run A.
        b: Pass or fail per item ID, run B.

    Returns:
        Items that pass only in A, items that pass only in B, and the p-value.
    """
    ids = a.keys() & b.keys()
    only_a = sum(a[i] and not b[i] for i in ids)
    only_b = sum(b[i] and not a[i] for i in ids)
    n = only_a + only_b
    tail = sum(math.comb(n, j) for j in range(min(only_a, only_b) + 1))
    return only_a, only_b, min(1.0, 2 * tail / 2**n) if n else 1.0


def gold_pass(scores: dict[str, Any], key: str = "gold_pass_no_nn") -> dict[str, bool]:
    """Return gold pass per item. An item with an error or no schema fails (Q15)."""
    items = scores["items"]
    return {
        i["item_id"]: i["status"] != "error" and bool(i.get("contract", {}).get(key)) for i in items
    }


def _load(path: Path) -> dict[str, Any]:
    data: dict[str, Any] = json.loads(path.read_text())
    return data


def build(runs: list[tuple[str, str]], results_dir: Path) -> str:
    """Build the results table and the paired tests of each run against the first run.

    Args:
        runs: (label, run ID) pairs. The first run is the reference for the tests.
        results_dir: The results directory.

    Returns:
        Markdown text.
    """
    scores = [_load(results_dir / "summaries" / f"{r}.scores.json") for _, r in runs]
    records = [_load(results_dir / f"{r}.json") for _, r in runs]
    text = markdown([row(lb, s, rc) for (lb, _), s, rc in zip(runs, scores, records, strict=True)])
    for key in ("gold_pass_no_nn", "gold_pass_full"):
        ref = gold_pass(scores[0], key)
        text += f"\nPaired McNemar on {key}, against {runs[0][0]}:\n\n"
        for (label, _), s in zip(runs[1:], scores[1:], strict=True):
            a, b, p = mcnemar(gold_pass(s, key), ref)
            text += f"- {label}: passes only here {a}, only in {runs[0][0]} {b}, p = {p:.4f}\n"
    return text
