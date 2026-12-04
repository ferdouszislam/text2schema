"""T54: validate semantic pass (t2s.eval.semantic) against the audit verdicts.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t54_semantic.py dev|test
  dev   tuning split: the 30 T50 audit items and the strict passes (develop here only)
  test  held-out split: the 60 T53 audit items and the strict passes (run once, frozen)
  sanity  all items, no embeddings: gold against itself must pass; gold put in one table, and
          gold without foreign keys, must fail
Truth: an audited item is correct when it has no MISS or WRONG unit; strict passes count as
correct. Reports the confusion matrix, accuracy and Cohen's kappa on the audited items, the
semantic pass share of strict passes, and each disagreement with its findings.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS
from t50_audit_pack import RUN, population

from t2s.config import load_settings
from t2s.eval.semantic import semantic_check
from t2s.model import Attribute, Schema, Table
from t2s.run import tune_ids

SPLITS = {"dev": ("data/audit/t50_labels.jsonl", False, False),
          "test": ("data/audit/t53_labels.jsonl", True, True)}  # fmt: skip


def truth(labels: str) -> dict[str, bool]:
    """Return the audit verdict per item: True when no unit is MISS or WRONG."""
    out: dict[str, bool] = {}
    for line in Path(labels).read_text().splitlines():
        r = json.loads(line)
        item = r["unit"].split("#")[0]
        out[item] = out.get(item, True) and r["label"] not in ("MISS", "WRONG")
    return out


def kappa(pairs: list[tuple[bool, bool]]) -> float:
    """Return Cohen's kappa of two boolean raters."""
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    pa, pb = sum(a for a, _ in pairs) / n, sum(b for _, b in pairs) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def run(split: str) -> list[str]:
    """Score the audited items and the strict passes of one split."""
    labels, held_out, v2 = SPLITS[split]
    want = truth(labels)
    _, fails, _ = population(held_out, v2)
    failed = {r["item_id"] for r, _, _ in fails}
    st = load_settings()
    tune = tune_ids(list(ITEMS), st.split_size, st.split_seed)
    got: dict[str, list[str]] = {}
    for line in Path(f"results/{RUN}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        item = rec["item_id"]
        if (item in tune) == held_out or not rec.get("final_schema"):
            continue
        if item in failed and item not in want:
            continue
        it = ITEMS[item]
        f = semantic_check(Schema.model_validate(rec["final_schema"]), it.gold_schema,
                           it.description, EMBED)  # fmt: skip
        got[item] = [f"{x.check}: {x.detail}" for x in f]
    return report(split, want, got, failed)


def report(
    split: str, want: dict[str, bool], got: dict[str, list[str]], failed: set[str]
) -> list[str]:
    """Return the summary lines."""
    audited = [(want[i], not got[i]) for i in want if i in got]
    c = Counter(audited)
    passes = [i for i in got if i not in failed]
    lines = [f"# T54 semantic pass vs audit verdicts ({split})", "",
             "| audit \\ semantic | pass | fail |", "|---|---|---|",
             f"| correct | {c[(True, True)]} | {c[(True, False)]} |",
             f"| model error | {c[(False, True)]} | {c[(False, False)]} |", "",
             f"Audited items {len(audited)}; accuracy "
             f"{sum(a == b for a, b in audited) / len(audited):.2f}; kappa {kappa(audited):.2f}.",
             f"Strict passes {len(passes)}; semantic pass {sum(not got[i] for i in passes)}.", "",
             "## Disagreements", ""]  # fmt: skip
    for i in sorted(want):
        if i in got and want[i] != (not got[i]):
            lines.append(f"- {i} audit {'correct' if want[i] else 'error'}: "
                         f"{'; '.join(got[i]) or 'semantic pass'}")  # fmt: skip
    lines += ["", "## Strict passes that fail semantic", ""]
    lines += [f"- {i}: {'; '.join(got[i])}" for i in sorted(passes) if got[i]]
    return lines


def sanity() -> list[str]:
    """Return pass counts for gold, gold in one table, and gold without foreign keys."""
    n, ok, one, nofk = 0, 0, 0, 0
    for it in ITEMS.values():
        g = it.gold_schema
        big = Table(name="everything", attributes=[
            Attribute(table="everything", name=f"{a.table}_{a.name}", dtype=a.dtype)
            for a in g.attributes()])  # fmt: skip
        bare = Schema(tables=[t.model_copy(update={"inclusions": []}) for t in g.tables])
        n += 1
        ok += not semantic_check(g, g, it.description, None)
        one += not semantic_check(Schema(tables=[big]), g, it.description, None)
        nofk += not semantic_check(bare, g, it.description, None)
    return ["# T54 semantic pass sanity (all items, no embeddings)", "",
            f"Items {n}. Semantic pass: gold {ok}; gold in one table {one}; "
            f"gold without foreign keys {nofk}."]  # fmt: skip


if __name__ == "__main__":
    split = sys.argv[1]
    out = sanity() if split == "sanity" else run(split)
    Path(f"results/summaries/t54_semantic_{split}.md").write_text("\n".join(out) + "\n")
    print("\n".join(out))
