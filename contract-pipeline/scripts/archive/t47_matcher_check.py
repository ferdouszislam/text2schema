"""T47: how much strict gold pass depends on the column matcher threshold.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t47_matcher_check.py
The scorer matches columns by name: exact, LCS >= 0.75, then embedding cosine >= 0.7. The
RSchema paper uses a lower embedding threshold (0.6). For each run and split: strict at 0.7
and at 0.6. Then every column pair that 0.6 adds for final-c5-gepa on the tuning split, so a
reader can judge if the added pairs are right.
"""

import json
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS

from t2s.align import align
from t2s.config import load_settings
from t2s.eval.metrics import contract_metrics
from t2s.model import Schema
from t2s.run import tune_ids

RUNS = ["final-c2_f2", "final-c5-base", "final-c5-gepa", "final-c3"]
OUT = Path("results/summaries/t47_matcher_check.md")


def scores(run: str, th: float) -> dict[str, tuple[bool, set[tuple[str, str]]]]:
    out = {}
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if rec.get("status") == "error" or not rec.get("final_schema"):
            out[rec["item_id"]] = (False, set())
            continue
        gen, gold = Schema.model_validate(rec["final_schema"]), ITEMS[rec["item_id"]].gold_schema
        al = align(gen, gold, EMBED, embed_threshold=th, content=True)
        m = contract_metrics(gen, gold, al, 3, 10)
        out[rec["item_id"]] = (bool(m["gold_pass_full"]), set(al.pairs))
    return out


def main() -> None:
    s = load_settings()
    tune = set(tune_ids(list(ITEMS), s.split_size, s.split_seed))
    lines = [
        "# T47 strict gold pass by embedding threshold of the column matcher",
        "",
        "| run | split | items | strict at 0.7 | strict at 0.6 |",
        "|---|---|---|---|---|",
    ]
    added: list[str] = []
    for run in RUNS:
        hi, lo = scores(run, 0.7), scores(run, 0.6)
        for split, keep in (("tune", lambda i: i in tune), ("held-out", lambda i: i not in tune)):
            ids = [i for i in hi if keep(i)]
            a, b = (sum(d[i][0] for i in ids) / len(ids) for d in (hi, lo))
            lines.append(f"| {run} | {split} | {len(ids)} | {a:.3f} | {b:.3f} |")
        if run == "final-c5-gepa":
            for i in sorted(i for i in hi if i in tune):
                new = sorted(lo[i][1] - hi[i][1])
                flip = " (strict fail -> pass)" if lo[i][0] and not hi[i][0] else ""
                added += [f"- {i}{flip}: " + "; ".join(f"{p} ~ {q}" for p, q in new)] if new else []
    lines += ["", "Pairs added at 0.6, final-c5-gepa, tuning split:", "", *added, ""]
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
