"""T52: rubric judge (prompts/audit_judge.txt, model gpt-oss-120b) for strict failures.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t52_judge.py check
     ... t52_judge.py score RUN [RUN ...]
check: label the T50 audit units with the judge and compare with the audit labels
  (agreement, Cohen's kappa, confusion matrix, item verdicts), and count the adjudication
  of the verdict-changing disagreements (data/audit/t52_adjudication.jsonl).
score: for each run and split, judged pass = the item has a schema and no v2 error unit
  that the judge labels MISS or WRONG. Paired exact McNemar against the first run.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import ITEMS, mcnemar
from t50_audit_pack import show, units

from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.extract import parse_json
from t2s.llm import LLMClient, load_prompt
from t2s.model import Schema
from t2s.run import tune_ids

LABELS = ("MISS", "WRONG", "CONV", "SCORER", "GOLD")
S = load_settings(judge_model="gpt-oss-120b", judge_reasoning="medium")
CLIENT = LLMClient(S)
VERSION, TEMPLATE = load_prompt(Path("prompts/audit_judge.txt"))


def judge(iid: str, gen: Schema, us: list[str]) -> list[str]:
    """Return one label per unit; "NONE" when the answer has no valid label for it."""
    prompt = TEMPLATE.format(
        description=ITEMS[iid].description, gold="\n".join(show(ITEMS[iid].gold_schema)),
        generated="\n".join(show(gen)), units="\n".join(f"u{i}: {u}" for i, u in enumerate(us)),
    )  # fmt: skip
    try:
        got = parse_json(CLIENT.complete(prompt, VERSION, "judge").content)
    except (LLMError, LLMResponseError):
        return ["NONE"] * len(us)
    out = []
    for i in range(len(us)):
        v = got.get(f"u{i}")
        lab = v.get("label") if isinstance(v, dict) else v
        out.append(lab if lab in LABELS else "NONE")
    return out


def kappa(pairs: list[tuple[str, str]]) -> float:
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in ca) / (n * n)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def check() -> list[str]:
    rows = [json.loads(x) for x in Path("data/audit/t50_labels.jsonl").read_text().splitlines()]
    recs = {json.loads(x)["item_id"]: json.loads(x) for x in
            Path("results/final-c5-gepa.items.jsonl").read_text().splitlines()}  # fmt: skip
    items: dict[str, list[dict]] = {}  # type: ignore[type-arg]
    for r in rows:
        items.setdefault(r["unit"].split("#")[0], []).append(r)
    pairs, verdicts = [], []
    for iid, us in items.items():
        gen = Schema.model_validate(recs[iid]["final_schema"])
        got = judge(iid, gen, [u["error"] for u in us])
        pairs += [(u["label"], g) for u, g in zip(us, got, strict=True)]
        bad = ("MISS", "WRONG")
        verdicts.append((all(u["label"] not in bad for u in us), all(g not in bad for g in got)))
    head = "| audit \\ judge | " + " | ".join((*LABELS, "NONE")) + " |"
    conf = [head, "|---" * 7 + "|"]
    for a in LABELS:
        conf.append(f"| {a} | " + " | ".join(str(sum(p == (a, b) for p in pairs))
                                             for b in (*LABELS, "NONE")) + " |")  # fmt: skip
    agree = sum(a == b for a, b in pairs) / len(pairs)
    same = sum(a == b for a, b in verdicts)
    return [f"Units {len(pairs)}: agreement {agree:.3f}, Cohen's kappa {kappa(pairs):.3f}.", "",
            *conf, "", f"Item verdict (correct by the rubric) agrees on {same} of "
            f"{len(verdicts)} items. Audit says correct: {sum(a for a, _ in verdicts)}; "
            f"judge says correct: {sum(b for _, b in verdicts)}.", "", *adjudication()]  # fmt: skip


def adjudication() -> list[str]:
    """Count who was right on the disagreements that change an item verdict."""
    path = Path("data/audit/t52_adjudication.jsonl")
    if not path.exists():
        return []
    rows = [json.loads(x) for x in path.read_text().splitlines()]
    right = Counter(r["right"] for r in rows)
    return [
        f"Adjudicated disagreements where one side says MISS or WRONG: {len(rows)}. "
        f"Audit label kept: {right['audit']}. Judge label taken: {right['judge']}.",
        "",
    ]


def judged(rec: dict) -> tuple[bool, bool]:  # type: ignore[type-arg]
    """Return (strict v2 pass, judged pass) of one item."""
    if rec.get("status") == "error" or not rec.get("final_schema"):
        return False, False
    gen = Schema.model_validate(rec["final_schema"])
    us = units(gen, ITEMS[rec["item_id"]].gold_schema, v2=True)[0]
    if not us:
        return True, True
    return False, not {"MISS", "WRONG"} & set(judge(rec["item_id"], gen, us))


def score(runs: list[str]) -> list[str]:
    tune = set(tune_ids(list(ITEMS), S.split_size, S.split_seed))
    lines = ["| run | split | items | strict v2 | judged pass | vs first run (only first / "
             "only this, p) |", "|---|---|---|---|---|---|"]  # fmt: skip
    for split, keep in (("tune", tune), ("held-out", set(ITEMS) - tune)):
        base: dict[str, bool] = {}
        for run in runs:
            recs = [json.loads(x) for x in Path(f"results/{run}.items.jsonl").read_text()
                    .splitlines()]  # fmt: skip
            res = {r["item_id"]: judged(r) for r in recs if r["item_id"] in keep}
            n = len(res)
            j = {i: v[1] for i, v in res.items()}
            base = base or j
            b = sum(base[i] and not j[i] for i in j)
            c = sum(j[i] and not base[i] for i in j)
            sv2 = sum(v[0] for v in res.values()) / n
            lines.append(f"| {run} | {split} | {n} | {sv2:.3f} | {sum(j.values()) / n:.3f} | "
                         f"{b} / {c}, p = {mcnemar(b, c):.4f} |")  # fmt: skip
    return [*lines, ""]


if __name__ == "__main__":
    mode, runs = sys.argv[1], sys.argv[2:]
    body = check() if mode == "check" else score(runs)
    name = "check" if mode == "check" else "score_" + "_".join(runs)
    title = f"# T52 rubric judge ({VERSION}, gpt-oss-120b, reasoning medium): {mode}"
    text = "\n".join([title, "", *body])
    Path(f"results/summaries/t52_judge_{name}.md").write_text(text)
    print(text)
