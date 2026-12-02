"""Review sheet of failing items for human labels (grading check). Run:
source scripts/env.sh && uv run python scripts/archive/review_sheet.py [run_id] [n]

Takes n random items (seed 664) that fail the gold check in the run, lists each gold
disagreement without NotNull, and pre-labels it with a judge model of another family
(gpt-oss-120b) as model_error, alternative, or gold_error. The labels are a first pass for a
human to confirm in the "human" column. Writes results/review/<run_id>.md and .csv.
"""

import csv
import json
import random
import sys
from pathlib import Path

from t2s import log
from t2s.align import align, project_with_drops, restrict
from t2s.config import load_settings
from t2s.data import rschema
from t2s.ddl import to_ddl
from t2s.errors import LLMError
from t2s.extract import code_block
from t2s.feedback import rule
from t2s.gold import gold_contract
from t2s.llm import LLMClient, load_prompt
from t2s.model import ItemRecord, RunRecord, Violation
from t2s.verify.check import check_contracts

OUT = Path("results/review")
LABELS = ("model_error", "alternative", "gold_error")


def disagreements(r: ItemRecord, item: rschema.Item, embed: object) -> list[Violation]:
    """Return the gold violations of the final schema, without NotNull."""
    assert r.final_schema is not None
    al = align(r.final_schema, item.gold_schema, embed)  # type: ignore[arg-type]
    spec, _ = project_with_drops(gold_contract(item.gold_schema), al, r.final_schema)
    impl, _ = restrict(r.final_schema.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, 3, 10.0)
    return [v for v in res.violations if type(v.constraint).__name__ != "NotNull"]


def judge(judge_llm: LLMClient, item: rschema.Item, gen: str, vs: list[Violation]) -> list[dict]:
    version, template = load_prompt(Path("prompts/review_judge.txt"))
    lines = [f"{n}. {v.direction.replace('_', ' ')}: {rule(v.constraint)}"
             for n, v in enumerate(vs, 1)]  # fmt: skip
    prompt = template.format(description=item.description, gold=item.gold_ddl, generated=gen,
                             disagreements="\n".join(lines))  # fmt: skip
    try:
        out = json.loads(code_block(judge_llm.complete(prompt, version, "review").content))
    except (json.JSONDecodeError, LLMError):  # a bad judge answer leaves the labels empty
        return [{} for _ in vs]
    by_n = {e.get("n"): e for e in out if isinstance(e, dict)} if isinstance(out, list) else {}
    return [by_n.get(n, {}) for n in range(1, len(vs) + 1)]


def main() -> None:
    log.configure("warning")
    run_id = sys.argv[1] if len(sys.argv) > 1 else "final-c2_f2"
    n = int(sys.argv[2]) if len(sys.argv) > 2 else 50
    s = load_settings(None)
    items = {
        i.item_id: i for i in rschema.read_processed(s.data_dir / "processed" / "rschema.jsonl")
    }
    embed = LLMClient(s).embed
    judge_llm = LLMClient(load_settings(None, model="gpt-oss-120b", reasoning_effort="low"))
    rec = RunRecord.model_validate_json(Path(f"results/{run_id}.json").read_text())
    scores = {i["item_id"]: i for i in json.loads(
        Path(f"results/summaries/{run_id}.scores.json").read_text())["items"]}  # fmt: skip
    fails = [r for r in rec.items if r.final_schema is not None
             and not scores[r.item_id].get("contract", {}).get("gold_pass_no_nn")]  # fmt: skip
    rows, md = [], [f"# Review sheet: {run_id}, {n} random failing items (seed 664)", ""]
    for r in random.Random(664).sample(fails, min(n, len(fails))):
        item, gen = items[r.item_id], to_ddl(r.final_schema)  # type: ignore[arg-type]
        vs = disagreements(r, item, embed)
        labels = judge(judge_llm, item, gen, vs)
        md += [f"## {r.item_id}", "", item.description, "", "Reference:", "```sql",
               item.gold_ddl.strip(), "```", "Generated:", "```sql", gen.strip(), "```", "",
               "| # | disagreement | judge | reason | human |",
               "|---|---|---|---|---|"]  # fmt: skip
        for k, (v, lab) in enumerate(zip(vs, labels, strict=True), 1):
            text = f"{v.direction.replace('_', ' ')}: {rule(v.constraint)}"
            md.append(f"| {k} | {text} | {lab.get('label', '')} | {lab.get('reason', '')} | |")
            rows.append({"item_id": r.item_id, "n": k, "disagreement": text,
                         "judge": lab.get("label", ""), "reason": lab.get("reason", ""),
                         "human": ""})  # fmt: skip
        md.append("")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{run_id}.md").write_text("\n".join(md))
    with (OUT / f"{run_id}.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    counts = {lab: sum(r["judge"] == lab for r in rows) for lab in (*LABELS, "")}
    print(json.dumps({"items": n, "disagreements": len(rows), "judge": counts}))


if __name__ == "__main__":
    main()
