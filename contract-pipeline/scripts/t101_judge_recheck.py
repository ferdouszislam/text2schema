"""T101: a second look at the frozen rubric judge (T55) before the final evaluations.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t101_judge_recheck.py MODE
The audit labels of T50 (30 tuning items) and T53 (60 held-out items) were written by Claude,
the experiment agent, with one rater (data/audit/t50_rubric.md). No person labelled them. So
the numbers of T55 are agreement between two models, not agreement with a person.
  check    from the cache: the judge against those labels again (the numbers of T55), the
           2 x 2 table of item verdicts for each split, and the share of units where the 5
           votes agree.
  retest   5 new votes per item (samples 5 to 9) on the same 90 items: do the item verdicts
           of the two sets of 5 votes agree? This measures the judge against itself.
  pack     a pack for a person: 40 of the 60 T53 items (each item that the judge fails, and
           judge passes drawn with seed 101 up to 40), in random order. It does not show the
           verdict of the judge or of the audit. Labels go to data/audit/t101_labels.jsonl:
           one line per item ("unit": item#item, as in T70), with "label": "correct" (no
           model error) or "error" (the generated schema misses or contradicts something
           that the text requires). A second person labels a copy,
           data/audit/t101_labels_2.jsonl.
  summary  the labels of the person against the judge and against the Claude audit, and the
           two persons against each other when the second file is there (no LLM calls).
"""

import json
import random
import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import t55_judge as t55
from t30_compile_contract import ITEMS
from t50_audit_pack import show
from t52_judge import kappa
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.config import load_settings
from t2s.llm import LLMClient
from t2s.model import Schema

OUT = Path("results/summaries")
LABELS, KEY = Path("data/audit/t101_labels.jsonl"), Path("data/audit/t101_key.json")
Item = tuple[str, Schema, list[str], list[str]]  # item, generated schema, units, audit labels


def client() -> LLMClient:
    return LLMClient(load_settings(judge_model=t55.FROZEN[0], judge_reasoning=t55.FROZEN[1],
                                   max_tokens=16384))  # fmt: skip


def audited(split: str) -> list[Item]:
    """Return the audited items of a split with their units and audit labels."""
    rows = [json.loads(x) for x in Path(t55.AUDITS[split]).read_text().splitlines()]
    recs = {json.loads(x)["item_id"]: json.loads(x) for x in
            Path("results/final-c5-gepa.items.jsonl").read_text().splitlines()}  # fmt: skip
    by: dict[str, list[dict[str, Any]]] = {}
    for r in rows:
        by.setdefault(r["unit"].split("#")[0], []).append(r)
    return [(i, Schema.model_validate(recs[i]["final_schema"]), [u["error"] for u in us],
             [u["label"] for u in us]) for i, us in sorted(by.items())]  # fmt: skip


def votes(cl: LLMClient, it: Item, ks: range) -> list[list[str]]:
    return [t55.ask(cl, it[0], it[1], it[2], k) for k in ks]


def ok(labels: list[str]) -> bool:
    return not set(t55.BAD) & set(labels)


def majority(vs: list[list[str]]) -> list[str]:
    return [Counter(col).most_common(1)[0][0] for col in zip(*vs, strict=True)]


def check() -> list[str]:
    cl, lines = client(), ["# T101 check: the frozen judge against the Claude audit labels", ""]
    for split in ("dev", "test"):
        items = audited(split)
        vs = [votes(cl, it, range(t55.FROZEN[2])) for it in tqdm(items, desc=split)]
        pairs = [(ok(it[3]), ok(majority(v))) for it, v in zip(items, vs, strict=True)]
        c = Counter(pairs)
        cols = [col for v in vs for col in zip(*v, strict=True)]
        same = sum(len(set(col)) == 1 for col in cols)
        acc = sum(a == b for a, b in pairs) / len(pairs)
        lines += [f"## {split} ({len(items)} items)", "",
                  f"Verdict accuracy {acc:.2f}, kappa "
                  f"{kappa([(str(a), str(b)) for a, b in pairs]):.2f}.", "",
                  "| audit (rows), judge (columns) | pass | fail |", "|---|---|---|",
                  f"| correct | {c[True, True]} | {c[True, False]} |",
                  f"| error | {c[False, True]} | {c[False, False]} |", "",
                  f"Units {len(cols)}: the 5 votes agree on {same} "
                  f"({same / len(cols):.2f}).", ""]  # fmt: skip
    return lines


def retest() -> list[str]:
    cl = client()
    items = [it for s in ("dev", "test") for it in audited(s)]
    with ThreadPoolExecutor(16) as ex:
        new = list(tqdm(ex.map(lambda it: votes(cl, it, range(5, 10)), items),
                        total=len(items), desc="new votes"))  # fmt: skip
    old = [votes(cl, it, range(5)) for it in items]
    a, b = [ok(majority(v)) for v in old], [ok(majority(v)) for v in new]
    truth = [ok(it[3]) for it in items]
    flips = [it[0] for it, x, y in zip(items, a, b, strict=True) if x != y]
    return ["# T101 retest: the judge against itself (5 new votes per item)", "",
            f"Items {len(items)} (T50 and T53). The two sets of 5 votes give the same verdict on "
            f"{len(items) - len(flips)} ({1 - len(flips) / len(items):.2f}); kappa "
            f"{kappa([(str(x), str(y)) for x, y in zip(a, b, strict=True)]):.2f}.",
            f"Judge passes: first set {sum(a)}, second set {sum(b)}; the audit says correct "
            f"{sum(truth)}.",
            f"Accuracy against the audit: first set "
            f"{sum(x == t for x, t in zip(a, truth, strict=True)) / len(items):.2f}, second set "
            f"{sum(y == t for y, t in zip(b, truth, strict=True)) / len(items):.2f}.",
            f"Items whose verdict changes: {', '.join(flips) or 'none'}.", ""]  # fmt: skip


def pack() -> list[str]:
    cl, rng = client(), random.Random(101)
    items = audited("test")
    judge = {it[0]: ok(majority(votes(cl, it, range(t55.FROZEN[2])))) for it in items}
    fails = [it for it in items if not judge[it[0]]]
    picked = fails + rng.sample([it for it in items if judge[it[0]]], 40 - len(fails))
    rng.shuffle(picked)
    lines = ["# T101 pack: is the generated schema correct for the requirements?", "",
             "For each item, read the requirements, the gold schema and the generated schema. "
             "The differences list says where the two schemas differ. The requirements are the "
             "authority, not gold: gold is one valid design.", "",
             "- **correct**: each difference is a design choice that the requirements allow, a "
             "detail that gold invented, or the same thing under another name.",
             "- **error**: the generated schema has nothing for a table, column or rule that the "
             "requirements state or clearly imply, or it has a rule that the requirements "
             "contradict (for example a key that allows only one comment per user per post "
             "when nothing limits it).", "",
             "Notation: Table(col, col*) where * marks a primary-key column; PK(...) is the "
             "primary key; UQ(...) is a unique key; a->T(b) means column a must be a value of "
             "column b in table T (a foreign key).", ""]  # fmt: skip
    for n, (iid, gen, us, _) in enumerate(picked, 1):
        lines += [f"## {n}. {iid}", "", ITEMS[iid].description, "", "Gold schema:", "```",
                  *show(ITEMS[iid].gold_schema), "```", "Generated schema:", "```", *show(gen),
                  "```", "Differences:", *[f"- {u}" for u in us], ""]  # fmt: skip
    KEY.write_text(json.dumps({f"{it[0]}#item": {"judge": judge[it[0]], "audit": ok(it[3])}
                               for it in picked}, indent=0))  # fmt: skip
    if not LABELS.exists():
        LABELS.write_text("".join(json.dumps({"unit": f"{it[0]}#item", "label": ""}) + "\n"
                                  for it in picked))  # fmt: skip
    return lines


def read(p: Path) -> dict[str, bool]:
    """Return the filled labels of a labels file: True for correct."""
    rows = map(json.loads, p.read_text().splitlines())
    return {r["unit"]: r["label"] == "correct" for r in rows if r["label"]}


def summary() -> list[str]:
    key = json.loads(KEY.read_text())
    one = read(LABELS)
    lines = [f"# T101 a person against the judge ({len(one)} of {len(key)} items labelled)", "",
             "| compared with | same verdict | kappa |", "|---|---|---|"]  # fmt: skip
    others = {"judge": {i: bool(v["judge"]) for i, v in key.items()},
              "Claude audit": {i: bool(v["audit"]) for i, v in key.items()}}  # fmt: skip
    second = LABELS.with_name("t101_labels_2.jsonl")
    if second.exists():
        others["second person"] = read(second)
    for name, got in others.items():
        ids = [i for i in one if i in got]
        same = sum(one[i] == got[i] for i in ids)
        k = kappa([(str(one[i]), str(got[i])) for i in ids]) if ids else float("nan")
        lines.append(f"| {name} | {same} of {len(ids)} | {k:.2f} |")
    c = Counter((one[i], key[i]["judge"]) for i in one)
    lines += ["", "| person (rows), judge (columns) | pass | fail |", "|---|---|---|",
              f"| correct | {c[True, True]} | {c[True, False]} |",
              f"| error | {c[False, True]} | {c[False, False]} |", "",
              "The pack has each item that the judge fails and a sample of its passes, so these "
              "numbers describe the pack, not all held-out items.", ""]  # fmt: skip
    return lines


if __name__ == "__main__":
    mode = sys.argv[1]
    text = "\n".join({"check": check, "retest": retest, "pack": pack, "summary": summary}[mode]())
    (OUT / f"t101_judge_{mode}.md").write_text(text)
    print(text if mode != "pack" else text[:1500])
