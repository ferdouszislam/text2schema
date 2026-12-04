"""T58: convention rules (src/t2s/conventions.py) on C5-GEPA contracts, tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t58_conventions.py \
       measure|score [RUN]
  measure  how tuning gold uses NOT NULL, and the foreign-key gaps of the run's schemas
  score    recompile the run's stored contracts with each rule alone and with all rules; no LLM
           calls. Strict and no_nn (content matching), and paper table, attribute, PK and FK
           accuracy with the bge-m3 matcher (upper bound) and the substring matcher (lower
           bound). Paired exact McNemar on strict against no rules.
RUN defaults to final-c5-gepa. Items with no contract score 0.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS, mcnemar
from t56_rschema_metric import bge
from t57_z3_value import NONE, scores

from t2s.align import align
from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.conventions import apply
from t2s.eval.metrics import contract_metrics
from t2s.eval.rschema_metric import Names, rschema_scores
from t2s.eval.semantic import sentences, supported, words
from t2s.model import Contract, Schema
from t2s.run import tune_ids

S = load_settings()
TUNE = sorted(set(tune_ids(list(ITEMS), S.split_size, S.split_seed)))
VARIANTS = {"none": (), "not_null": ("not_null",), "event_keys": ("event_keys",),
            "refs": ("refs",), "all": ("not_null", "event_keys", "refs")}  # fmt: skip
PAPER = ("table_acc", "attr_acc", "pk_acc", "fk_acc")


def contracts(run: str) -> dict[str, Contract | None]:
    recs = [json.loads(x) for x in Path(f"results/{run}.items.jsonl").read_text().splitlines()]
    return {r["item_id"]: Contract.model_validate(r["contract"]) if r.get("contract") else None
            for r in recs if r["item_id"] in TUNE}  # fmt: skip


def measure(run: str) -> list[str]:
    """Return NOT NULL use in tuning gold and the foreign-key gaps of the run's schemas."""
    c: Counter[str] = Counter()
    for iid, k in contracts(run).items():
        g = ITEMS[iid].gold_schema
        for t in g.tables:
            fk = {a for i in t.inclusions for a in i.from_attrs}
            nn = {n.attr for n in t.not_nulls}
            for a in t.attributes:
                role = "foreign-key" if a.name in fk else "other"
                c[f"gold {role} columns"] += 1
                c[f"gold {role} columns NOT NULL"] += a.name in nn
        if k is None:
            continue
        s = compile_contract(k)
        p2g = dict(align(s, g, EMBED, content=True).pairs)
        gen = {tuple(p2g.get(f"{t.name}.{a}") for a in i.from_attrs)
               for t in s.tables for i in t.inclusions}  # fmt: skip
        for t in g.tables:
            for i in t.inclusions:
                src = tuple(f"{t.name}.{a}" for a in i.from_attrs)
                kept = all(x in p2g.values() for x in src)
                c["gold FK " + ("present" if src in gen else "column kept, no FK" if kept
                                else "column missing")] += 1  # fmt: skip
    return [f"- {k}: {v}" for k, v in sorted(c.items())] + ["", *missing(run)]


def missing(run: str) -> list[str]:
    """Return the gold columns that the run misses in items that fail strict only for them."""
    recs = {json.loads(x)["item_id"]: json.loads(x)
            for x in Path(f"results/{run}.items.jsonl").read_text().splitlines()}  # fmt: skip
    c: Counter[str] = Counter()
    for iid in TUNE:
        if not recs[iid].get("final_schema"):
            continue
        g, s = ITEMS[iid].gold_schema, Schema.model_validate(recs[iid]["final_schema"])
        al = align(s, g, EMBED, content=True)
        m = contract_metrics(s, g, al, 3, 10)
        if not m["gold_pass_no_nn"] or m["gold_pass_full"]:
            continue
        c["items"] += 1
        sents, gt = sentences(ITEMS[iid].description), {t.name: t for t in g.tables}
        matched = {q.split(".")[0] for _, q in al.pairs}
        for q in al.missing:
            tn, col = q.split(".", 1)
            fk = {a for i in gt[tn].inclusions for a in i.from_attrs}
            said = bool(words(col)) and supported([words(col)], sents)
            c[f"{'table matched' if tn in matched else 'table unmatched'}, "
              f"{'foreign key' if col in fk else 'other'}, "
              f"{'text names it' if said else 'text silent'}"] += 1  # fmt: skip
    return ["## Missing gold columns in items that pass no_nn but fail strict", "",
            *[f"- {k}: {v}" for k, v in sorted(c.items())]]  # fmt: skip


def score(run: str) -> list[str]:
    """Return one row per rule variant on the tuning split."""
    ks = contracts(run)
    out = {v: {i: compile_contract(apply(k, r)) if k else None for i, k in ks.items()}
           for v, r in VARIANTS.items()}  # fmt: skip
    up = bge(out)
    lines = ["| rules | strict | no_nn | " + " | ".join(f"{m} (up / low)" for m in PAPER)
             + " | strict vs none (lost / gained, p) |", "|---|---|---|" + "---|" * 5]  # fmt: skip
    base: dict[str, float] = {}
    for v, got in out.items():
        st = {i: scores(s.model_dump() if s else None, i) for i, s in got.items()}
        base = base or {i: x[0] for i, x in st.items()}
        b = sum(base[i] > x[0] for i, x in st.items())
        c = sum(x[0] > base[i] for i, x in st.items())
        pa = [_paper(got, n) for n in (up, NONE)]
        cells = [f"{100 * pa[0][m]:.1f} / {100 * pa[1][m]:.1f}" for m in PAPER]
        lines.append(f"| {v} | {_mean(st, 0):.3f} | {_mean(st, 1):.3f} | " + " | ".join(cells)
                     + f" | {b} / {c}, p = {mcnemar(b, c):.4f} |")  # fmt: skip
    return lines


def _mean(st: dict[str, list[float]], k: int) -> float:
    return sum(x[k] for x in st.values()) / len(st)


def _paper(got: dict[str, Schema | None], n: Names) -> dict[str, float]:
    sc = [rschema_scores(s, ITEMS[i].gold_schema, n) for i, s in got.items()]
    return {m: sum(x[m] for x in sc) / len(sc) for m in PAPER}


if __name__ == "__main__":
    mode, run = sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "final-c5-gepa"
    body = measure(run) if mode == "measure" else score(run)
    text = "\n".join([f"# T58 convention rules, {mode}: {run}, tuning split (100 items)", "",
                      *body, ""])  # fmt: skip
    Path(f"results/summaries/t58_conventions_{mode}_{run}.md").write_text(text)
    print(text)
