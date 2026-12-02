"""T102: the headline metric: the share of correct schemas, from the judge and a person's labels.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t102_calibrate.py MODE
Population: the held-out items of the cleaned gold (T98), with the stored C5-GEPA designs and
the verdicts of the frozen judge (results/summaries/t72_loop_base_test.json). Each item is in
one stratum:
  same     Z3 finds no difference from gold: correct, no label needed
  none     no schema: wrong, no label needed
  pass     Z3 finds differences, and the judge passes the item
  fail     Z3 finds differences, and the judge fails the item
A person labels a random sample of "pass" and of "fail" (data/audit/t101_labels.jsonl).
  pack2      adds 60 items to the 40 of T101 (which are a random sample of each stratum: T53
             drew its 60 items at random from the items with differences). New items: 41 of
             "pass" and 19 of "fail" that T53 did not draw, seed 102, in random order, with no
             verdict shown. The pack is results/summaries/t102_pack2.md; the 60 units are
             added to the labels file and the key (data/audit/t101_key.json).
  calibrate  the estimate of t2s.eval.calibrate from the labels of the person, with its 95%
             bootstrap interval, next to the judged pass with no correction. With the file
             data/audit/t101_labels_2.jsonl, the same for the second person, and the agreement
             of the two.
  audit      as calibrate, with the Claude audit labels of T53 in place of a person. This
             shows what the script gives; it is not a result for the paper.
"""

import json
import random
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
import t101_judge_recheck as t101
from t30_compile_contract import ITEMS
from t50_audit_pack import units
from t52_judge import kappa
from t98_cleaned_gold import CLEAN
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.eval.calibrate import calibrated
from t2s.fds import show
from t2s.model import Schema

OUT = Path("results/summaries")
WORD = {"pass": "passes", "fail": "fails"}
Pop = dict[str, tuple[str, Schema | None, list[str]]]  # item -> stratum, schema, differences


def population() -> Pop:
    """Return the stratum, the schema and the differences of each held-out item (Z3, no model)."""
    clean = {json.loads(x)["id"] for x in CLEAN.read_text(encoding="utf-8").splitlines() if x}
    base = json.loads((OUT / "t72_loop_base_test.json").read_text())
    loop.HELD_OUT = True
    made = {i: s for i, s in loop.make("base").items() if i in clean}

    def one(i: str) -> tuple[str, Schema | None, list[str]]:
        s = made[i]
        if s is None:
            return "none", None, []
        us: list[str] = units(s, ITEMS[i].gold_schema, v2=True)[0]
        return ("same" if not us else "pass" if base[i]["judged"] else "fail"), s, us

    with ThreadPoolExecutor(8) as ex:
        return dict(zip(made, tqdm(ex.map(one, made), total=len(made), desc="differences"),
                        strict=True))  # fmt: skip


def pack2() -> list[str]:
    pop, rng = population(), random.Random(102)
    key = json.loads(t101.KEY.read_text())
    seen = {it[0] for it in t101.audited("test")}
    picked = [i for s, n in (("pass", 41), ("fail", 19))
              for i in rng.sample(sorted(i for i, v in pop.items() if v[0] == s and i not in seen),
                                  n)]  # fmt: skip
    rng.shuffle(picked)
    lines = ["# T102 pack, part 2: is the generated schema correct for the requirements?", "",
             "The labels and the notation are those of part 1 "
             "(results/summaries/t101_judge_pack.md). Fill the lines of these items in "
             "data/audit/t101_labels.jsonl.", ""]  # fmt: skip
    for n, i in enumerate(picked, len(key) + 1):
        _, s, us = pop[i]
        assert s is not None
        lines += [f"## {n}. {i}", "", ITEMS[i].description, "", "Gold schema:", "```",
                  *show(ITEMS[i].gold_schema), "```", "Generated schema:", "```", *show(s),
                  "```", "Differences:", *[f"- {u}" for u in us], ""]  # fmt: skip
    new = {f"{i}#item": {"judge": pop[i][0] == "pass"} for i in picked if f"{i}#item" not in key}
    t101.KEY.write_text(json.dumps(key | new, indent=0))
    with t101.LABELS.open("a") as f:
        f.writelines(json.dumps({"unit": u, "label": ""}) + "\n" for u in new)
    return lines


def estimate(name: str, labels: dict[str, bool], pop: Pop) -> list[str]:
    """Return the report lines for one set of labels (unit -> correct)."""
    size = {s: sum(v[0] == s for v in pop.values()) for s in ("same", "none", "pass", "fail")}
    got = {s: [ok for u, ok in sorted(labels.items()) if pop.get(u.split("#")[0], ("",))[0] == s]
           for s in ("pass", "fail")}  # fmt: skip
    total = len(pop)
    raw = (size["same"] + size["pass"]) / total
    lines = [f"## {name}", "",
             "| stratum | items | labelled | labelled correct |", "|---|---|---|---|",
             f"| no difference from gold (correct) | {size['same']} | | |",
             f"| no schema (wrong) | {size['none']} | | |"]  # fmt: skip
    lines += [f"| the judge {WORD[s]} | {size[s]} | {len(got[s])} | {sum(got[s])} |"
              for s in ("pass", "fail")]  # fmt: skip
    if not got["pass"] or not got["fail"]:
        return [*lines, "", "No estimate: each of the two judge strata needs labels.", ""]
    est, lo, hi = calibrated([(size[s], got[s]) for s in ("pass", "fail")], size["same"], total)
    return [*lines, "",
            f"Judged pass with no correction: {raw:.3f} ({total} items).",
            f"**Share of correct schemas, corrected with the labels: {est:.3f} "
            f"(95% interval {lo:.3f} to {hi:.3f}).**", ""]  # fmt: skip


def calibrate(audit: bool) -> list[str]:
    pop = population()
    if audit:
        labels = {f"{it[0]}#item": t101.ok(it[3]) for it in t101.audited("test")}
        return ["# T102 calibration with the Claude audit labels of T53 (not a person)", "",
                *estimate("Claude audit, 60 items", labels, pop)]  # fmt: skip
    one = t101.read(t101.LABELS)
    lines = ["# T102 the share of correct schemas (held-out, cleaned gold, stored C5-GEPA)", "",
             *estimate(f"Person 1 ({len(one)} labels)", one, pop)]  # fmt: skip
    second = t101.LABELS.with_name("t101_labels_2.jsonl")
    if second.exists():
        two = t101.read(second)
        both = sorted(set(one) & set(two))
        same = sum(one[u] == two[u] for u in both)
        k = kappa([(str(one[u]), str(two[u])) for u in both]) if both else float("nan")
        lines += [*estimate(f"Person 2 ({len(two)} labels)", two, pop),
                  f"The two persons give the same label on {same} of {len(both)} items "
                  f"(kappa {k:.2f}).", ""]  # fmt: skip
    return lines


if __name__ == "__main__":
    mode = sys.argv[1]
    text = "\n".join(pack2() if mode == "pack2" else calibrate(mode == "audit"))
    name = {"pack2": "t102_pack2", "audit": "t102_calibrate_audit"}.get(mode, "t102_calibrate")
    (OUT / f"{name}.md").write_text(text)
    print(text[:2500])
