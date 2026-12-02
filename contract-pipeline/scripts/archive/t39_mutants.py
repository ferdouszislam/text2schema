"""T39: mutation score of LLM contracts (after nl2postcond, Endres et al., FSE 2024).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t39_mutants.py
Mutants of the gold contract (NotNull left out): weak mutants drop one gold rule; strong
mutants add UNIQUE on one non-key gold column (at most 5 per item). The LLM contract, renamed
to gold names, kills a weak mutant when it implies the dropped rule, and a strong mutant when
it does not imply the added rule (Z3, k = 3). The check reports item AUC and run Spearman
against gold_pass_no_nn, with the same runs as T28.
"""

import json
from pathlib import Path

from t28_metric_check import auc, spearman

from t2s.align import align, project_with_drops
from t2s.config import load_settings
from t2s.data import rschema
from t2s.eval.contract_score import score_contract
from t2s.gold import gold_contract
from t2s.llm import LLMClient
from t2s.loop import contract_tables
from t2s.model import Alignment, Contract, Key, NotNull, Schema
from t2s.verify.check import check_contracts

S = load_settings()
ITEMS = {i.item_id: i for i in rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl")}
EMBED = LLMClient(S).embed
RUNS = ["tune-base", "tune-t10-prompt2", "tune-t15-reason-cite", "tune-t16-cite",
        "tune-t17-reason-narrow", "tune-t18-narrow", "tune-t3-staged", "tune-t4-vote5",
        "tune-t8-reason", "tune-t9-json"]  # fmt: skip


def implies(c: Contract, r: object) -> bool:
    one = Contract(attributes=c.attributes, source="gold", **_one(r))
    res = check_contracts(c, one, 3, 10)
    return not any(v.direction == "too_weak" for v in res.violations)


def _one(r: object) -> dict[str, list[object]]:
    name = {"Key": "keys", "FD": "fds", "Inclusion": "inclusions", "NotNull": "not_nulls"}
    return {name[type(r).__name__]: [r]}


def mutation_score(c: Contract, gold: Schema) -> float:
    al = align(contract_tables(c), gold, EMBED)
    flipped = Alignment(pairs=[(g, p) for p, g in al.pairs], extra=al.missing, missing=al.extra)
    renamed, _ = project_with_drops(c, flipped, gold)
    renamed = renamed.model_copy(update={"attributes": gold.attributes()})
    g = gold_contract(gold)
    weak = [r for r in g.constraints() if not isinstance(r, NotNull)]
    keyed = {(k.table, a) for k in g.keys for a in k.attrs}
    strong = [Key(table=a.table, attrs=[a.name], primary=False) for a in gold.attributes()
              if (a.table, a.name) not in keyed][:5]  # fmt: skip
    kills = sum(implies(renamed, r) for r in weak) + sum(not implies(renamed, r) for r in strong)
    return kills / max(len(weak) + len(strong), 1)


def run_rows(run: str) -> list[tuple[bool, float, float]]:
    sc = json.loads(Path(f"results/summaries/{run}.scores.json").read_text())["items"]
    label = {x["item_id"]: bool(x["contract"]["gold_pass_no_nn"]) for x in sc if "contract" in x}
    out = []
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if not rec.get("contract") or rec["item_id"] not in label:
            continue
        c, gold = Contract.model_validate(rec["contract"]), ITEMS[rec["item_id"]].gold_schema
        out.append((label[rec["item_id"]], mutation_score(c, gold),
                    score_contract(c, gold, EMBED).score))  # fmt: skip
    return out


if __name__ == "__main__":
    per = {r: run_rows(r) for r in RUNS}
    every = [x for v in per.values() for x in v]
    rate = [sum(y for y, _, _ in v) / len(v) for v in per.values()]
    lines = ["# T39 mutation score vs the T28 score", "",
             f"Runs: {len(per)}; items: {len(every)}", "",
             "| metric | item AUC | run Spearman |", "|---|---|---|"]  # fmt: skip
    for j, name in ((1, "mutation score"), (2, "T28 score")):
        a = auc([x[j] for x in every if x[0]], [x[j] for x in every if not x[0]])
        rho = spearman([sum(x[j] for x in v) / len(v) for v in per.values()], rate)
        lines.append(f"| {name} | {a:.3f} | {rho:.3f} |")
    lines += ["", "| run | pass | mutation | T28 |", "|---|---|---|---|"]
    for (r, v), pr in zip(per.items(), rate, strict=True):
        ms, ts = (sum(x[j] for x in v) / len(v) for j in (1, 2))
        lines.append(f"| {r} | {pr:.2f} | {ms:.3f} | {ts:.3f} |")
    Path("results/summaries/t39_mutants.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
