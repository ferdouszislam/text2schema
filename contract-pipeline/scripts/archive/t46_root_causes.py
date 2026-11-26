"""T46: root-cause classes of the strict failures of one run (default final-c5-gepa).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t46_root_causes.py \
     [RUN] [tune|heldout]
Content table matching. Each violated key or foreign key (NOT NULL is out of scope) gets one
class. Rules are compared in generated names after the gold contract is projected (T45).
Key, too strong (the schema key is not a gold key):
  gold key dropped: the gold table has a key, but a key column has no match, so the scorer
     drops it and any schema key counts as too strong (a scorer artifact)
  gold has no key: the gold table declares no key
  narrower: the schema key is a proper subset of a gold key
  other: a different key (for example a natural key where gold uses a surrogate)
Key, too weak (a gold key the schema does not enforce):
  wider: a schema key is a proper superset of it (for example an added time column)
  key on extra column: the schema keys this table only on columns gold does not have
  other: a different key
Foreign key, too weak: not declared (the schema has no FK from these columns) or wrong
  target (an FK from these columns goes elsewhere). Too strong: gold has no FK from these
  columns, or gold sends them elsewhere (counted under too weak).
Flag "fuzzy": a rule column is matched to a gold column with another normal name.
Also: missing gold columns by the T34 classes, and the item failure cause. For items that fail
on missing columns only, the set of T34 classes (B3 merged to id or attr): the items one fix
class could turn into a pass.
"""

import json
import re
import sys
from collections import Counter
from pathlib import Path

import t34_missing_cols as t34
from t30_compile_contract import EMBED, ITEMS

from t2s.align import align, normalize, project_with_drops, restrict
from t2s.config import load_settings
from t2s.gold import gold_contract
from t2s.model import Inclusion, Key, Schema
from t2s.run import tune_ids
from t2s.verify.check import check_contracts

t34.CONTENT = True
RUN = sys.argv[1] if len(sys.argv) > 1 else "final-c5-gepa"
SPLIT = sys.argv[2] if len(sys.argv) > 2 else "tune"
OUT = Path(f"results/summaries/t46_root_causes_{RUN}_{SPLIT}.md")


def _keys(cs: list[object], table: str) -> list[set[str]]:
    return [set(c.attrs) for c in cs if isinstance(c, Key) and c.table == table]


def _fks(cs: list[object], table: str, attrs: list[str]) -> list[Inclusion]:
    return [c for c in cs if isinstance(c, Inclusion) and c.from_table == table
            and c.from_attrs == attrs]  # fmt: skip


def key_class(v: object, spec: list[object], impl: list[object], ctx: dict) -> str:  # type: ignore[type-arg]
    k: Key = v.constraint  # type: ignore[attr-defined]
    a = set(k.attrs)
    if v.direction == "too_strong":  # type: ignore[attr-defined]
        gold = _keys(spec, k.table)
        if not gold:
            return "gold key dropped" if ctx["gold_has_key"].get(k.table) else "gold has no key"
        if any(a < g for g in gold):
            return "narrower"
        return "other (UNIQUE)" if not k.primary else "other"
    mine = _keys(impl, k.table)
    if any(m > a for m in mine):
        return "wider"
    return "key on extra column" if not mine else "other"


def fk_class(v: object, spec: list[object], impl: list[object]) -> str | None:
    f: Inclusion = v.constraint  # type: ignore[attr-defined]
    if v.direction == "too_weak":  # type: ignore[attr-defined]
        return "wrong target" if _fks(impl, f.from_table, f.from_attrs) else "not declared"
    return None if _fks(spec, f.from_table, f.from_attrs) else "gold has no FK"


def fuzzy(v: object, to_gold: dict[str, str]) -> bool:
    c = v.constraint  # type: ignore[attr-defined]
    cols = ([f"{c.table}.{x}" for x in c.attrs] if isinstance(c, Key)
            else [f"{c.from_table}.{x}" for x in c.from_attrs]
            + [f"{c.to_table}.{x}" for x in c.to_attrs])  # fmt: skip
    return any(normalize(q.split(".")[1]) != normalize(to_gold.get(q, q).split(".")[1])
               for q in cols)  # fmt: skip


def _short(cls: str) -> str:
    return re.sub(r" (not )?in text$", "", cls)


def item(rec: dict, rules: Counter[str], cols: Counter[str], only: Counter[str]) -> str:  # type: ignore[type-arg]
    """Add the item's violation and missing-column classes. Return its failure cause."""
    if rec.get("status") == "error" or not rec.get("final_schema"):
        return "no answer"
    it = ITEMS[rec["item_id"]]
    gen, gold = Schema.model_validate(rec["final_schema"]), it.gold_schema
    al = align(gen, gold, EMBED, content=True)
    spec_c, _ = project_with_drops(gold_contract(gold), al, gen)
    impl_c, _ = restrict(gen.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl_c, spec_c, 3, 10)
    spec, impl = list(spec_c.constraints()), list(impl_c.constraints())
    t2g = {p.split(".")[0]: q.split(".")[0] for p, q in al.pairs}
    ctx = {"gold_has_key": {g: bool(t.keys) for t in gold.tables for g, h in t2g.items()
                            if h == t.name}}  # fmt: skip
    to_gold = dict(al.pairs)
    bad = [v for v in res.violations if type(v.constraint).__name__ in ("Key", "Inclusion")]
    for v in bad:
        kind = type(v.constraint).__name__
        c = key_class(v, spec, impl, ctx) if kind == "Key" else fk_class(v, spec, impl)
        if c is not None:
            tag = " (fuzzy)" if fuzzy(v, to_gold) else ""
            rules[f"{kind} {v.direction.replace('_', ' ')}: {c}{tag}"] += 1
    mc = t34.classify(gen, gold, it.description)
    cols.update(mc)
    rule_bad = bool(bad) or res.timeouts > 0
    if al.missing and not rule_bad:
        only[" + ".join(sorted({_short(k) for k in mc}))] += 1
    if al.missing and rule_bad:
        return "missing columns and wrong rule"
    return "missing columns" if al.missing else "wrong rule" if rule_bad else "pass"


def table(title: str, c: Counter[str]) -> list[str]:
    n = sum(c.values())
    rows = [f"| {k} | {v} | {v / max(n, 1):.3f} |" for k, v in sorted(c.items())]
    return [f"| {title} | count | share |", "|---|---|---|", *rows, ""]


def main() -> None:
    s = load_settings()
    tune = set(tune_ids(list(ITEMS), s.split_size, s.split_seed))
    keep = (lambda i: i in tune) if SPLIT == "tune" else (lambda i: i not in tune)
    recs = [json.loads(x) for x in Path(f"results/{RUN}.items.jsonl").read_text().splitlines()]
    recs = [r for r in recs if keep(r["item_id"])]
    rules: Counter[str] = Counter()
    cols: Counter[str] = Counter()
    only: Counter[str] = Counter()
    causes = Counter(item(r, rules, cols, only) for r in recs)
    lines = [f"# T46 root-cause classes: {RUN}, {SPLIT} split ({len(recs)} items)", "",
             *table("item result", causes), *table("violated key or FK, class", rules),
             *table("missing gold column, T34 class", cols),
             *table("items failing on columns only, classes present", only)]  # fmt: skip
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
