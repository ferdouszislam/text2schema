"""T51: check scorer v2 against the T50 audit labels, then compare v1 and v2 strict per run.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t51_scorer_v2.py \
     [AUDIT_LABELS] [RUN ...]
Part 1: for each labelled unit of the audit, is it still an error unit under v2? A good v2
removes SCORER units and keeps MISS and WRONG units. Units that only v2 finds are listed.
Part 2: strict (gold_pass_full, content table matching, errors count as fails) under v1 and
v2 on the tuning and held-out splits, with the paired exact McNemar test.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import ITEMS, mcnemar
from t50_audit_pack import units

from t2s.config import load_settings
from t2s.model import Schema
from t2s.run import tune_ids

LABELS = Path(sys.argv[1] if len(sys.argv) > 1 else "data/audit/t50_labels.jsonl")
RUNS = sys.argv[2:] or ["final-c5-gepa", "final-c5-base", "final-c5-stack", "final-c2_f2"]
OUT = Path(f"results/summaries/t51_scorer_v2_{LABELS.stem}.md")


def recs(run: str) -> dict[str, dict]:  # type: ignore[type-arg]
    lines = Path(f"results/{run}.items.jsonl").read_text().splitlines()
    return {r["item_id"]: r for r in map(json.loads, lines)}


def audit_check(run: str) -> list[str]:
    rows = [json.loads(x) for x in LABELS.read_text().splitlines()]
    by_item: dict[str, list[dict]] = {}  # type: ignore[type-arg]
    for r in rows:
        by_item.setdefault(r["unit"].split("#")[0], []).append(r)
    kept: Counter[str] = Counter()
    total: Counter[str] = Counter()
    new: list[str] = []
    rs = recs(run)
    for iid, us in by_item.items():
        gen = Schema.model_validate(rs[iid]["final_schema"])
        v2 = set(units(gen, ITEMS[iid].gold_schema, v2=True)[0])
        old = {u["error"] for u in us}
        for u in us:
            total[u["label"]] += 1
            kept[u["label"]] += u["error"] in v2
        new += [f"- {iid}: {e}" for e in sorted(v2 - old)]
    head = ["| label | units | still an error under v2 | removed |", "|---|---|---|---|"]
    body = [f"| {k} | {total[k]} | {kept[k]} | {total[k] - kept[k]} |" for k in sorted(total)]
    return [*head, *body, "", f"Units that only v2 finds: {len(new)}", "", *new, ""]


def strict(rec: dict, v2: bool) -> bool:  # type: ignore[type-arg]
    if rec.get("status") == "error" or not rec.get("final_schema"):
        return False
    gen = Schema.model_validate(rec["final_schema"])
    return not units(gen, ITEMS[rec["item_id"]].gold_schema, v2=v2)[0]


def compare(run: str, ids: set[str]) -> str:
    pairs = [(strict(r, False), strict(r, True)) for i, r in recs(run).items() if i in ids]
    n = len(pairs)
    a, b = sum(x for x, _ in pairs), sum(y for _, y in pairs)
    up, down = sum(y and not x for x, y in pairs), sum(x and not y for x, y in pairs)
    return f"{n} | {a / n:.3f} | {b / n:.3f} | {up} | {down} | {mcnemar(up, down):.4f}"


def main() -> None:
    s = load_settings()
    tune = set(tune_ids(list(ITEMS), s.split_size, s.split_seed))
    held = set(ITEMS) - tune
    lines = [f"# T51 scorer v2 against the audit labels ({LABELS.name})", "",
             *audit_check("final-c5-gepa"), "## Strict under v1 and v2", "",
             "| run | split | items | v1 | v2 | v2 only | v1 only | p |",
             "|---|---|---|---|---|---|---|---|"]  # fmt: skip
    for run in RUNS:
        for name, ids in (("tune", tune), ("held-out", held)):
            lines.append(f"| {run} | {name} | {compare(run, ids)} |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
