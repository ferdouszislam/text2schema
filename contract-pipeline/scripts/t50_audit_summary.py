"""T50: summarize the audit labels (data/audit/t50_labels.jsonl, rubric t50_rubric.md).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t50_audit_summary.py [t53]
With t53: the held-out labels (data/audit/t53_labels.jsonl, 60 items, scorer v2 units).
Label shares overall and per unit kind (T table, C column, R rule), item verdicts, and an
estimate of the strict rate if every sampled failure that is correct by the rubric passed:
(strict passes + failures with a schema x share correct) / split items. Items with no
schema stay failures. The interval
is the 95% Wilson interval of the share, carried through the same formula.
"""

import json
import sys
from collections import Counter, defaultdict
from math import sqrt
from pathlib import Path

from t50_audit_pack import population

LABELS = ("MISS", "WRONG", "CONV", "SCORER", "GOLD")
RUNS = {  # name: (labels, title, held out, v2, out)
    "t50": ("data/audit/t50_labels.jsonl", "T50 audit of 30 strict failures (final-c5-gepa, "
            "tuning split)", False, False, "results/summaries/t50_audit.md"),
    "t53": ("data/audit/t53_labels.jsonl", "T53 audit of 60 strict failures (final-c5-gepa, "
            "held-out split, scorer v2)", True, True, "results/summaries/t53_audit.md"),
}  # fmt: skip


def wilson(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Return the 95% Wilson interval of k successes in n trials."""
    p, d = k / n, 1 + z * z / n
    mid, half = (p + z * z / (2 * n)) / d, z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return mid - half, mid + half


def main(name: str) -> None:
    labels, title, held_out, v2, out = RUNS[name]
    rows = [json.loads(x) for x in Path(labels).read_text().splitlines()]
    kinds: dict[str, Counter[str]] = defaultdict(Counter)
    model: Counter[str] = Counter()
    for r in rows:
        kinds["all"][r["label"]] += 1
        kinds[r["error"][0]][r["label"]] += 1
        item = r["unit"].split("#")[0]
        model[item] += r["label"] in ("MISS", "WRONG")
    lines = [f"# {title}", "",
             "| units | n | " + " | ".join(LABELS) + " |", "|---" * 7 + "|"]  # fmt: skip
    for k, name in (("all", "all"), ("T", "gold table"), ("C", "gold column"), ("R", "rule")):
        c, n = kinds[k], sum(kinds[k].values())
        lines.append(f"| {name} | {n} | " + " | ".join(f"{c[x]} ({c[x] / n:.2f})" for x in LABELS)
                     + " |")  # fmt: skip
    n = len(model)
    ok, one = sum(v == 0 for v in model.values()), sum(v == 1 for v in model.values())
    lines += ["", f"Items: {n}. Correct by the rubric: {ok}. One model error: {one}. "
              f"Two or more: {n - ok - one}.", ""]  # fmt: skip
    total, fails, none = population(held_out, v2)
    passed = total - len(fails) - none
    lo, hi = wilson(ok, n)
    est = [(passed + len(fails) * s) / total for s in (ok / n, lo, hi)]
    split = "Held-out" if held_out else "Tuning"
    lines += [f"{split} items {total}; strict passes {passed}; no schema {none}; "
              f"failures with a schema {len(fails)}.",
              f"Strict if correct-by-rubric failures passed: {est[0]:.2f} "
              f"(95% interval {est[1]:.2f} to {est[2]:.2f}).", ""]  # fmt: skip
    Path(out).write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "t50")
