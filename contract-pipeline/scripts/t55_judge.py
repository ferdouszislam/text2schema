"""T55: validate a rubric judge as an item-level metric (prompts/audit_judge_v2.txt).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t55_judge.py \
       dev|test MODEL REASONING [VOTES]
     ... t55_judge.py score RUN [RUN ...]
  dev   the T50 audit (30 tuning items, v1 units): develop the judge here only
  test  the T53 audit (60 held-out items, v2 units): run once with the frozen judge
  score judged pass of each run on the held-out split with the frozen judge (FROZEN), and a
        paired exact McNemar test against the first run
The judge labels each error unit of an item; the item passes when no label is MISS or WRONG.
Labels are read with a pattern ("uN": {"label": "X"), so slightly broken JSON still counts;
a unit with no label is NONE, and NONE units are counted in the report. Max tokens 16384.
With VOTES > 1 the judge answers VOTES times (cached samples) and each unit takes the
majority label (ties: the first answer). Reports item accuracy and Cohen's kappa against the
audit verdicts, unit agreement and kappa, and each item disagreement.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import ITEMS, mcnemar
from t50_audit_pack import show, units
from t52_judge import LABELS, kappa

from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.llm import LLMClient, load_prompt
from t2s.model import Schema
from t2s.run import tune_ids

AUDITS = {"dev": "data/audit/t50_labels.jsonl", "test": "data/audit/t53_labels.jsonl"}
VERSION, TEMPLATE = load_prompt(Path("prompts/audit_judge_v2.txt"))
BAD = ("MISS", "WRONG")
FROZEN = ("gemma-4-31b", "medium", 5)  # selected on dev, tested once on T53 (kappa 0.68)


def ask(client: LLMClient, iid: str, gen: Schema, us: list[str], sample: int) -> list[str]:
    """Return one label per unit from one judge answer; NONE for a missing or bad label."""
    prompt = TEMPLATE.format(
        description=ITEMS[iid].description, gold="\n".join(show(ITEMS[iid].gold_schema)),
        generated="\n".join(show(gen)), units="\n".join(f"u{i}: {u}" for i, u in enumerate(us)),
    )  # fmt: skip
    try:
        text = client.complete(prompt, VERSION, "judge", sample).content
    except (LLMError, LLMResponseError):
        return ["NONE"] * len(us)
    got = dict(re.findall(r'"u(\d+)"\s*:\s*\{?\s*"label"\s*:\s*"(\w+)"', text))
    return [got.get(str(i), "NONE") if got.get(str(i)) in LABELS else "NONE"
            for i in range(len(us))]  # fmt: skip


def judge(client: LLMClient, iid: str, gen: Schema, us: list[str], votes: int) -> list[str]:
    """Return the majority label per unit over votes answers."""
    answers = [ask(client, iid, gen, us, k) for k in range(votes)]
    return [Counter(col).most_common(1)[0][0] for col in zip(*answers, strict=True)]


def main(split: str, model: str, reasoning: str, votes: int) -> list[str]:
    client = LLMClient(
        load_settings(judge_model=model, judge_reasoning=reasoning, max_tokens=16384)
    )
    rows = [json.loads(x) for x in Path(AUDITS[split]).read_text().splitlines()]
    recs = {json.loads(x)["item_id"]: json.loads(x) for x in
            Path("results/final-c5-gepa.items.jsonl").read_text().splitlines()}  # fmt: skip
    items: dict[str, list[dict]] = {}  # type: ignore[type-arg]
    for r in rows:
        items.setdefault(r["unit"].split("#")[0], []).append(r)
    units, verdicts, diff = [], [], []
    for iid, us in sorted(items.items()):
        gen = Schema.model_validate(recs[iid]["final_schema"])
        got = judge(client, iid, gen, [u["error"] for u in us], votes)
        units += [(u["label"], g) for u, g in zip(us, got, strict=True)]
        a, j = all(u["label"] not in BAD for u in us), all(g not in BAD for g in got)
        verdicts.append((str(a), str(j)))
        if a != j:
            diff += [f"- {iid} audit {'correct' if a else 'error'}: " + "; ".join(
                f"#{n} {u['label']}->{g}" for n, (u, g) in enumerate(zip(us, got, strict=True))
                if (u["label"] in BAD) != (g in BAD))]  # fmt: skip
    acc = sum(a == b for a, b in verdicts) / len(verdicts)
    ua = sum(a == b for a, b in units) / len(units)
    return [f"# T55 rubric judge ({VERSION}, {model}, reasoning {reasoning}, votes {votes}): "
            f"{split}", "",
            f"Items {len(verdicts)}: verdict accuracy {acc:.2f}, kappa {kappa(verdicts):.2f}. "
            f"Audit says correct {sum(a == 'True' for a, _ in verdicts)}; judge says correct "
            f"{sum(b == 'True' for _, b in verdicts)}.",
            f"Units {len(units)}: agreement {ua:.2f}, kappa {kappa(units):.2f}; "
            f"no label {sum(b == 'NONE' for _, b in units)}.", "",
            "## Item disagreements", "", *diff, ""]  # fmt: skip


def passed(client: LLMClient, rec: dict) -> tuple[bool, bool]:  # type: ignore[type-arg]
    """Return (strict v2 pass, judged pass) of one item; no schema fails both."""
    if rec.get("status") == "error" or not rec.get("final_schema"):
        return False, False
    gen = Schema.model_validate(rec["final_schema"])
    us = units(gen, ITEMS[rec["item_id"]].gold_schema, v2=True)[0]
    if not us:
        return True, True
    return False, not set(BAD) & set(judge(client, rec["item_id"], gen, us, FROZEN[2]))


def score(runs: list[str]) -> list[str]:
    """Return a table of strict v2 and judged pass per run on the held-out split."""
    s = load_settings(judge_model=FROZEN[0], judge_reasoning=FROZEN[1], max_tokens=16384)
    client = LLMClient(s)
    keep = set(ITEMS) - set(tune_ids(list(ITEMS), s.split_size, s.split_seed))
    lines = ["| run | items | strict v2 | judged pass | vs first (only first / only this, p) |",
             "|---|---|---|---|---|"]  # fmt: skip
    base: dict[str, bool] = {}
    for run in runs:
        recs = [json.loads(x) for x in Path(f"results/{run}.items.jsonl").read_text()
                .splitlines()]  # fmt: skip
        res = {r["item_id"]: passed(client, r) for r in recs if r["item_id"] in keep}
        j = {i: v[1] for i, v in res.items()}
        base = base or j
        b, c = sum(base[i] and not j[i] for i in j), sum(j[i] and not base[i] for i in j)
        n = len(res)
        lines.append(
            f"| {run} | {n} | {sum(v[0] for v in res.values()) / n:.3f} | "
            f"{sum(j.values()) / n:.3f} | {b} / {c}, p = {mcnemar(b, c):.4f} |"
        )
    return [f"# T55 rubric judge ({VERSION}, {FROZEN}): held-out score", "", *lines, ""]


if __name__ == "__main__" and sys.argv[1] == "score":
    text = "\n".join(score(sys.argv[2:]))
    Path(f"results/summaries/t55_score_{'_'.join(sys.argv[2:])}.md").write_text(text)
    print(text)
elif __name__ == "__main__":
    split, model, reasoning = sys.argv[1:4]
    votes = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    out = main(split, model, reasoning, votes)
    Path(f"results/summaries/t55_judge_{split}_{model}_{reasoning}_v{votes}.md").write_text(
        "\n".join(out)
    )
    print("\n".join(out))
