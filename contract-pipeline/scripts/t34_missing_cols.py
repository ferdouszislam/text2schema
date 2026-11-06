"""T34: why gold columns go missing (strict gold pass needs every gold column matched).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t34_missing_cols.py RUN
Uses the compiled contract (T30) of each item. Each missing gold column gets one class:
  A1 table name: its gold table is unmatched, but an unmatched generated table holds at
     least half of that table's columns (lexical match): a table-name alignment miss
  A2 no table: its gold table is unmatched and no generated table holds its columns
  B1 other table: a generated column with the same normalized name is in another table
  B2 renamed: its table is matched and that table has an unmatched generated column
  B3 absent: none of the above; split by id-like name and by mention in the description
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS, compile_contract

from t2s.align import align, match_names, normalize
from t2s.eval.metrics import contract_metrics
from t2s.model import Contract, Schema

CONTENT = len(sys.argv) > 2 and sys.argv[2] == "content"
ID = re.compile(r"(^|_)(id|no|num|number|code)$", re.I)


def _cols(s: Schema, table: str) -> list[str]:
    return [a.name for t in s.tables if t.name == table for a in t.attributes]


def mentioned(col: str, text: str) -> bool:
    words = [w for w in normalize(col).split(" ") if w and w not in {"id", "no", "number", "code"}]
    low = text.lower()
    return bool(words) and all(w in low for w in words)


def classify(gen: Schema, gold: Schema, desc: str) -> Counter[str]:
    al = align(gen, gold, EMBED, content=CONTENT)
    tmap = {p.split(".")[0]: q.split(".")[0] for p, q in al.pairs}
    matched_gold_t = set(tmap.values())
    matched_gen_t = set(tmap)
    free_gen_t = [t.name for t in gen.tables if t.name not in matched_gen_t]
    extra = {q.split(".")[0] for q in al.extra}
    gen_cols = {normalize(a.name): a.table for a in gen.attributes()}
    out: Counter[str] = Counter()
    for q in al.missing:
        gt, gc = q.split(".", 1)
        if gt not in matched_gold_t:
            need = len(_cols(gold, gt))
            hit = max(
                (len(match_names(_cols(gen, t), _cols(gold, gt))) for t in free_gen_t), default=0
            )
            out["A1 table name" if need and hit * 2 >= need else "A2 no table"] += 1
        elif normalize(gc) in gen_cols and gen_cols[normalize(gc)] != _gen_of(tmap, gt):
            out["B1 other table"] += 1
        elif _gen_of(tmap, gt) in extra:
            out["B2 renamed"] += 1
        else:
            kind = "id" if ID.search(gc) else "attr"
            out[f"B3 absent {kind} {'in text' if mentioned(gc, desc) else 'not in text'}"] += 1
    return out


def _gen_of(tmap: dict[str, str], gold_table: str) -> str | None:
    return next((g for g, h in tmap.items() if h == gold_table), None)


def junctions(gen: Schema, gold: Schema) -> Counter[str]:
    """Classify each unmatched junction-style gold table (2+ FKs, at most 4 columns)."""
    al = align(gen, gold, EMBED, content=CONTENT)
    t2g = {q.split(".")[0]: p.split(".")[0] for p, q in al.pairs}
    links = {frozenset((i.from_table, i.to_table)) for t in gen.tables for i in t.inclusions}
    out: Counter[str] = Counter()
    for t in gold.tables:
        if t.name in t2g or len(t.inclusions) < 2 or len(t.attributes) > 4:
            continue
        ends = [t2g.get(i.to_table) for i in t.inclusions][:2]
        if None in ends:
            out["an end table unmatched"] += 1
        elif ends[0] == ends[1]:
            out["self relation"] += 1
        elif frozenset(ends) in links:
            out["present as a FK column"] += 1
        elif any({i.to_table for i in g.inclusions} >= set(ends) for g in gen.tables):
            out["junction table under another name"] += 1
        else:
            out["relationship absent"] += 1
    return out


def _bucket(k: int) -> str:
    return "0" if k == 0 else "1-2" if k <= 2 else "3-5" if k <= 5 else "6+"


def main(run: str) -> str:
    total: Counter[str] = Counter()
    only: Counter[str] = Counter()
    n = n_gold = strict_fail_cols_only = 0
    junc: Counter[str] = Counter()
    per_item: Counter[str] = Counter()
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if not rec.get("contract"):
            continue
        it = ITEMS[rec["item_id"]]
        gen = compile_contract(Contract.model_validate(rec["contract"]))
        n += 1
        n_gold += len(it.gold_schema.attributes())
        c = classify(gen, it.gold_schema, it.description)
        total.update(c)
        junc.update(junctions(gen, it.gold_schema))
        per_item[_bucket(sum(c.values()))] += 1
        m = contract_metrics(
            gen, it.gold_schema, align(gen, it.gold_schema, EMBED, content=CONTENT), 3, 10
        )
        if m["gold_pass_no_nn"] and not m["gold_pass_full"]:
            strict_fail_cols_only += 1
            if len(c) == 1:
                only[next(iter(c))] += 1
    miss = sum(total.values())
    lines = [f"# T34 missing gold columns ({run}, compiled contracts, content={CONTENT})", "",
             f"Items: {n}; gold columns: {n_gold}; missing: {miss} ({miss / n_gold:.1%})",
             f"Items that pass without NOT NULL but fail strict (missing columns only): "
             f"{strict_fail_cols_only}", "",
             "| class | columns | share | only class in item |", "|---|---|---|---|"]  # fmt: skip
    for k in sorted(total):
        lines.append(f"| {k} | {total[k]} | {total[k] / miss:.1%} | {only[k]} |")
    lines += [
        "",
        "Items by number of missing gold columns:",
        "",
        "| missing | items |",
        "|---|---|",
    ]
    lines += [f"| {k} | {per_item[k]} |" for k in ("0", "1-2", "3-5", "6+")]
    lines += ["", "Unmatched junction-style gold tables (2+ FKs, at most 4 columns):", "",
              "| what the generated schema has | tables |", "|---|---|"]  # fmt: skip
    lines += [f"| {k} | {v} |" for k, v in junc.most_common()]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    text = main(sys.argv[1])
    suffix = "_content" if CONTENT else ""
    Path(f"results/summaries/t34_missing_cols{suffix}.md").write_text(text)
    print(text)
