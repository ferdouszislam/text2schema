"""T28: which contract metric predicts end-to-end gold_pass_no_nn? Cached runs only.

Run: source scripts/env.sh && uv run python scripts/t28_metric_check.py
Per item: AUC of each metric against the item's gold_pass_no_nn.
Per run: Spearman between the run mean of each metric and the run pass rate. This is what a
prompt optimizer needs: rank prompts in the same order as the full pipeline does.
"""

import json
from pathlib import Path

from t2s.config import load_settings
from t2s.data import rschema
from t2s.eval.contract_score import score_contract
from t2s.llm import LLMClient
from t2s.model import Contract

S = load_settings()
ITEMS = {i.item_id: i for i in rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl")}
EMBED = LLMClient(S).embed
OUT = Path("results/summaries/t28_metric_check.md")
NAMES = (
    "syntactic_f1",
    "key_inc_f1",
    "z3_graded",
    "z3_rules_pass",
    "z3_pass",
    "z3_mix",
    "z3_mix_cov",
)


def rows(run: str) -> list[tuple[bool, dict[str, float]]]:
    sc = {
        x["item_id"]: x
        for x in json.loads(Path(f"results/summaries/{run}.scores.json").read_text())["items"]
    }
    out = []
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        x = sc.get(rec["item_id"], {})
        if not rec.get("contract") or "extraction" not in x or "contract" not in x:
            continue
        s = score_contract(
            Contract.model_validate(rec["contract"]), ITEMS[rec["item_id"]].gold_schema, EMBED
        )
        e = x["extraction"]
        ki = (e["Key"]["f1"] + e["Inclusion"]["f1"]) / 2
        m = {
            "syntactic_f1": e["f1"],
            "key_inc_f1": ki,
            "z3_graded": s.graded,
            "z3_rules_pass": float(not s.missing and not s.extra),
            "z3_mix": 0.5 * s.graded + 0.5 * float(not s.missing and not s.extra),
            "z3_mix_cov": 0.5 * s.graded
            + 0.5 * float(not s.missing and not s.extra) * s.coverage**2,
            "z3_pass": float(s.passed),
        }
        out.append((bool(x["contract"]["gold_pass_no_nn"]), m))
    return out


def auc(pos: list[float], neg: list[float]) -> float:
    """Return P(score of a pass > score of a fail), ties count one half."""
    return sum((a > b) + 0.5 * (a == b) for a in pos for b in neg) / (len(pos) * len(neg))


def _ranks(x: list[float]) -> list[float]:
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x: list[float], y: list[float]) -> float:
    """Return the Spearman rank correlation of x and y."""
    rx, ry = _ranks(x), _ranks(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    cov = sum((a - mx) * (b - my) for a, b in zip(rx, ry, strict=True))
    return cov / (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5


if __name__ == "__main__":
    runs = sorted(
        p.name[: -len(".items.jsonl")] for p in Path("results").glob("tune-*.items.jsonl")
    )
    runs = [r for r in runs if r != "tune-graph-eq"]
    per_run, every, seen = {}, [], set()
    for r in runs:
        key = hash(
            tuple(
                sorted(
                    json.dumps(json.loads(ln).get("contract"), sort_keys=True)
                    for ln in Path(f"results/{r}.items.jsonl").read_text().splitlines()
                )
            )
        )
        if key in seen:  # same contracts as an earlier run: only the loop changed
            continue
        seen.add(key)
        rr = rows(r)
        if len(rr) < 50:
            continue
        per_run[r] = rr
        every += rr
    lines = [
        "# T28 contract metric check",
        "",
        f"Runs: {len(per_run)}; items: {len(every)}",
        "",
        "| metric | item AUC | run Spearman |",
        "|---|---|---|",
    ]
    rate = [sum(y for y, _ in v) / len(v) for v in per_run.values()]
    for n in NAMES:
        a = auc([m[n] for y, m in every if y], [m[n] for y, m in every if not y])
        rho = spearman([sum(m[n] for _, m in v) / len(v) for v in per_run.values()], rate)
        lines.append(f"| {n} | {a:.3f} | {rho:.3f} |")
    lines += ["", "| run | pass | " + " | ".join(NAMES) + " |", "|---" * (len(NAMES) + 2) + "|"]
    for (r, v), pr in zip(per_run.items(), rate, strict=True):
        means = " | ".join(f"{sum(m[n] for _, m in v) / len(v):.3f}" for n in NAMES)
        lines.append(f"| {r} | {pr:.2f} | {means} |")
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
