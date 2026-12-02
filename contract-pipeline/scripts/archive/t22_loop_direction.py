"""T22: does each revision move the schema toward or away from gold? Run:
source scripts/env.sh && uv run python scripts/archive/t22_loop_direction.py [label=run_id ...]

For each C2 item and round, check the round's schema against the gold contract (aligned as in
eval/metrics.py) and count violations by direction and type. A revision moves toward gold when
its gold violations without NotNull go down. Writes results/summaries/t22_loop_direction.md,
.json, and .html (an Altair chart), and the per-round counts as t22_rows.csv.
"""

import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

import altair as alt
import pandas as pd

from t2s import log
from t2s.align import align, project_with_drops, restrict
from t2s.config import load_settings
from t2s.data import rschema
from t2s.gold import gold_contract
from t2s.llm import LLMClient
from t2s.model import RunRecord, Schema
from t2s.verify.check import check_contracts

RUNS = {"C2-F1": "final-c2_f1", "C2-F2": "final-c2_f2", "C2-F3": "final-c2_f3"}
OUT = Path("results/summaries/t22_loop_direction")


def gold_counts(gen: Schema, gold: Schema, embed: object) -> Counter[str]:
    """Return gold-contract violations of a schema, keyed direction:type."""
    al = align(gen, gold, embed)  # type: ignore[arg-type]
    spec, _ = project_with_drops(gold_contract(gold), al, gen)
    impl, _ = restrict(gen.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, 3, 10.0)
    return Counter(f"{v.direction}:{type(v.constraint).__name__}" for v in res.violations)


def _no_nn(c: Counter[str]) -> int:
    return sum(n for k, n in c.items() if not k.endswith("NotNull"))


def analyse(
    label: str, run_id: str, gold: dict[str, Schema], embed: object
) -> tuple[list[dict[str, object]], Counter[str]]:
    rec = RunRecord.model_validate_json(Path(f"results/{run_id}.json").read_text())
    rows: list[dict[str, object]] = []
    moves: Counter[str] = Counter()
    for item in rec.items:
        prev: Counter[str] | None = None
        for rnd in item.rounds:
            if rnd.schema_out is None:
                continue
            c = gold_counts(rnd.schema_out, gold[item.item_id], embed)
            for key, n in c.items():
                rows.append(
                    {"run": label, "item": item.item_id, "round": rnd.index, "kind": key, "n": n}
                )
            rows.append(
                {"run": label, "item": item.item_id, "round": rnd.index, "kind": "_checked", "n": 1}
            )
            if prev is not None:
                d = _no_nn(c) - _no_nn(prev)
                moves["toward" if d < 0 else "away" if d > 0 else "same"] += 1
                for key in set(c) | set(prev):
                    if c[key] != prev[key]:
                        moves[f"{key}:{'down' if c[key] < prev[key] else 'up'}"] += 1
            prev = c
    return rows, moves


def report(rows: list[dict[str, object]], moves: dict[str, Counter[str]]) -> str:
    df = pd.DataFrame(rows)
    checked = df[df.kind == "_checked"].groupby(["run", "round"]).n.sum()
    viol = df[df.kind != "_checked"].groupby(["run", "round", "kind"]).n.sum()
    mean = (viol / checked).unstack("kind").fillna(0).round(3)
    lines = ["# T22: gold-contract violations per checked schema, by round", "",
             "```", mean.to_string(), "```", "", "Schemas checked per round:", "",
             "```", checked.unstack("run").to_string(), "```", "",
             "# Revisions: toward or away from gold (violations without NotNull)", ""]  # fmt: skip
    for run, m in moves.items():
        n = m["toward"] + m["away"] + m["same"]
        lines.append(f"- {run}: {n} revisions; toward {m['toward']}, away {m['away']}, "
                     f"same {m['same']}")  # fmt: skip
        per = sorted((k, v) for k, v in m.items() if k.count(":") == 2)
        lines.append("  - " + ", ".join(f"{k} {v}" for k, v in per))
    plot = mean.stack().rename("mean").reset_index()
    plot[["direction", "type"]] = plot.kind.str.split(":", expand=True)
    chart = alt.Chart(plot).mark_line(point=True).encode(
        x="round:O", y=alt.Y("mean:Q", title="gold violations per schema"), color="run:N",
        strokeDash="direction:N").facet(column="type:N")  # fmt: skip
    chart.save(str(OUT.with_suffix(".html")))
    return "\n".join(lines) + "\n"


def main() -> None:
    log.configure("warning")
    runs = dict(a.split("=", 1) for a in sys.argv[1:]) or RUNS
    s = load_settings(None)
    gold = {i.item_id: i.gold_schema for i in
            rschema.read_processed(s.data_dir / "processed" / "rschema.jsonl")}  # fmt: skip
    embed = LLMClient(s).embed
    rows: list[dict[str, object]] = []
    moves: dict[str, Counter[str]] = defaultdict(Counter)
    for label, run_id in runs.items():
        r, m = analyse(label, run_id, gold, embed)
        rows += r
        moves[label] = m
    OUT.with_suffix(".json").write_text(
        json.dumps({k: dict(v) for k, v in moves.items()}, indent=1)
    )
    pd.DataFrame(rows).to_csv(
        OUT.with_name("t22_rows.csv"), index=False
    )  # per item and round, for T24
    text = report(rows, moves)
    OUT.with_suffix(".md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
