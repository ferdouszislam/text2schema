"""T67: pick one of 5 sampled designs with scores that use no gold; tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t67_select.py
The 5 designs per item are the T62 samples (cached; no new contract calls). Each score reads
only the requirements text and the schemas:
  agree    mean similarity to the other 4 designs (the T62 consensus score)
  cover    share of the word stems of the text that occur in a table or column name
  ground   share of the columns whose words all occur in one sentence of the text
  keys     share of the tables that have a primary key
  links    share of the tables that have a foreign key or are the target of one
  columns  number of columns
  combined sum of the ranks (among the 5 designs) of agree, cover, ground, keys and links
A pick is the design with the highest score; ties go to the lowest sample number. Gold metrics
of the picks: strict, no_nn, and the paper table F1, attribute F1, pk_tab and fk_tab (bge-m3
matcher). "mean of 5" is the expected value of a random pick; "best of 5" takes the best
design per metric (the ceiling of any pick). Part 2 asks if a score is a measurement: the
AUC of each score of the stored design against the audit verdict (T50 and T53 items).
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from t30_compile_contract import ITEMS
from t54_semantic import truth
from t56_rschema_metric import bge
from t57_z3_value import scores
from t58_conventions import contracts
from t62_consensus import RUN, K, agree, sample

from t2s.compile import compile_contract
from t2s.eval.rschema_metric import rschema_scores
from t2s.eval.semantic import sentences, supported, words
from t2s.model import Schema

PAPER = ("table_f1", "attr_f1", "pk_tab", "fk_tab")
GOLD = ("strict", "no_nn", *PAPER)
RANKED = ("agree", "cover", "ground", "keys", "links")
AUDITS = {"tuning": "data/audit/t50_labels.jsonl", "held-out": "data/audit/t53_labels.jsonl"}


def features(s: Schema | None, text: str) -> dict[str, float]:
    """Return the scores of one design that need only the text; -1 for no design."""
    if s is None or not s.tables:
        return dict.fromkeys(("cover", "ground", "keys", "links", "columns"), -1.0)
    sents = sentences(text)
    doc = set().union(*sents)
    names = [n for t in s.tables for n in (t.name, *(a.name for a in t.attributes))]
    used = {w[:5] for n in names for w in words(n)}
    cols = [a for a in s.attributes() if words(a.name)]
    linked = {t.name for t in s.tables if t.inclusions} | {
        i.to_table for t in s.tables for i in t.inclusions
    }
    n = len(s.tables)
    return {
        "cover": len(used & doc) / max(len(doc), 1),
        "ground": sum(supported([words(a.name)], sents) for a in cols) / max(len(cols), 1),
        "keys": sum(any(k.primary for k in t.keys) for t in s.tables) / n,
        "links": len(linked) / n if n > 1 else 1.0,
        "columns": float(len(s.attributes())),
    }


def designs() -> dict[str, list[Schema | None]]:
    """Return the 5 designs of each tuning item (sample 0 is the stored contract)."""
    ks = contracts(RUN)
    with ThreadPoolExecutor(8) as ex:
        new = list(ex.map(lambda p: sample(*p), [(i, k) for i in ks for k in range(1, K)]))
    return {i: [compile_contract(c) if c else None, *new[n * (K - 1) : (n + 1) * (K - 1)]]
            for n, (i, c) in enumerate(ks.items())}  # fmt: skip


def picks(ss: dict[str, list[Schema | None]]) -> list[str]:
    up = bge({str(k): {i: v[k] for i, v in ss.items()} for k in range(K)})
    gold: dict[str, list[dict[str, float]]] = {}
    feat: dict[str, list[dict[str, float]]] = {}
    for i, v in ss.items():
        st = [scores(s.model_dump() if s else None, i) for s in v]
        pa = [rschema_scores(s, ITEMS[i].gold_schema, up) for s in v]
        gold[i] = [{"strict": a[0], "no_nn": a[1], **{m: p[m] for m in PAPER}}
                   for a, p in zip(st, pa, strict=True)]  # fmt: skip
        f = [features(s, ITEMS[i].description) | {"agree": a}
             for s, a in zip(v, agree(v), strict=True)]  # fmt: skip
        for x in f:
            x["combined"] = sum(sum(y[m] < x[m] for y in f) for m in RANKED)
        feat[i] = f
    lines = ["| pick | " + " | ".join(GOLD) + " | picks that are not sample 0 "
             "| strict lost / gained |", "|---|" + "---|" * (len(GOLD) + 2)]  # fmt: skip

    def row(name: str, got: dict[str, dict[str, float]], moved: str = "", lg: str = "") -> None:
        cells = [f"{sum(g[m] for g in got.values()) / len(got):.3f}" for m in GOLD]
        lines.append(f"| {name} | " + " | ".join(cells) + f" | {moved} | {lg} |")

    row("sample 0", {i: g[0] for i, g in gold.items()})
    row("mean of 5", {i: {m: sum(x[m] for x in g) / K for m in GOLD} for i, g in gold.items()})
    for name in (*RANKED, "columns", "combined"):
        k = {i: max(range(K), key=lambda j, f=f: f[j][name]) for i, f in feat.items()}
        lost = sum(gold[i][0]["strict"] > gold[i][j]["strict"] for i, j in k.items())
        gain = sum(gold[i][j]["strict"] > gold[i][0]["strict"] for i, j in k.items())
        row(name, {i: gold[i][j] for i, j in k.items()}, str(sum(j > 0 for j in k.values())),
            f"{lost} / {gain}")  # fmt: skip
    row("best of 5", {i: {m: max(x[m] for x in g) for m in GOLD} for i, g in gold.items()})
    return lines


def auc(pairs: list[tuple[bool, float]]) -> float:
    """Return the chance that a correct item has a higher score than an incorrect item."""
    good, bad = [x for ok, x in pairs if ok], [x for ok, x in pairs if not ok]
    return sum((g > b) + 0.5 * (g == b) for g in good for b in bad) / (len(good) * len(bad))


def measure() -> list[str]:
    recs = {json.loads(x)["item_id"]: json.loads(x)
            for x in Path(f"results/{RUN}.items.jsonl").read_text().splitlines()}  # fmt: skip
    names = ("cover", "ground", "keys", "links", "columns")
    lines = ["| split | audited strict failures | audit correct | "
             + " | ".join(f"AUC {n}" for n in names) + " |",
             "|---|---|---|" + "---|" * 5]  # fmt: skip
    for split, path in AUDITS.items():
        want = truth(path)
        f = {i: features(Schema.model_validate(recs[i]["final_schema"]), ITEMS[i].description)
             for i in want}  # fmt: skip
        cells = [f"{auc([(want[i], f[i][n]) for i in want]):.2f}" for n in names]
        lines.append(f"| {split} | {len(want)} | {sum(want.values())} | " + " | ".join(cells)
                     + " |")  # fmt: skip
    return lines


if __name__ == "__main__":
    text = "\n".join([f"# T67 pick one of {K} designs without gold: {RUN}, tuning split "
                      "(100 items)", "", *picks(designs()), "",
                      "## Are the scores a measurement? AUC against the audit verdict", "",
                      *measure(), ""])  # fmt: skip
    Path(f"results/summaries/t67_select_{RUN}.md").write_text(text)
    print(text)
