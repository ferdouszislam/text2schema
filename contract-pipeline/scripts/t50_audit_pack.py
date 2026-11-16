"""T50: write the audit pack: a fixed sample of strict failures with one line per error unit.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t50_audit_pack.py [OUT]
Run final-c5-gepa, tuning split, items with a schema that fail strict; 30 drawn with seed 50.
An error unit is one of:
  T  a gold table with no matched generated table (all its columns are missing)
  C  one missing gold column of a matched gold table
  R  one violated rule that is not NOT NULL, as the T46 check finds it (generated names)
The judge labels each unit in data/audit/t50_labels.jsonl by the rubric in
data/audit/t50_rubric.md. Unit ids are stable: the pack and the labels use the same ids.
"""

import json
import random
import sys
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS

from t2s.align import align, project_with_drops, restrict
from t2s.config import load_settings
from t2s.gold import gold_contract
from t2s.model import Inclusion, Key, NotNull, Schema
from t2s.run import tune_ids
from t2s.verify.check import check_contracts

RUN, N, SEED = "final-c5-gepa", 30, 50


def show(s: Schema) -> list[str]:
    """Return one line per table: columns (key columns starred), keys, and foreign keys."""
    out = []
    for t in s.tables:
        pk = {a for k in t.keys if k.primary for a in k.attrs}
        cols = ", ".join(a.name + ("*" if a.name in pk else "") for a in t.attributes)
        ks = "; ".join(f"{'PK' if k.primary else 'UQ'}({','.join(k.attrs)})" for k in t.keys)
        fks = "; ".join(f"{','.join(i.from_attrs)}->{i.to_table}({','.join(i.to_attrs)})"
                        for i in t.inclusions)  # fmt: skip
        out.append(f"  {t.name}({cols})  {ks}  {fks}".rstrip())
    return out


def rule(c: object) -> str:
    if isinstance(c, Key):
        return f"{'PK' if c.primary else 'UQ'} {c.table}({','.join(c.attrs)})"
    if isinstance(c, Inclusion):
        return (f"FK {c.from_table}({','.join(c.from_attrs)}) -> "
                f"{c.to_table}({','.join(c.to_attrs)})")  # fmt: skip
    return f"{type(c).__name__} {c}"


def units(gen: Schema, gold: Schema, v2: bool = False) -> tuple[list[str], list[str]]:
    """Return the error units and the matched pairs with different names (v2: scorer v2)."""
    al = align(gen, gold, EMBED, content=True, v2=v2)
    matched = {q.split(".")[0] for _, q in al.pairs}
    out = [f"T {t.name}({', '.join(a.name for a in t.attributes)})"
           for t in gold.tables if t.name not in matched]  # fmt: skip
    out += [f"C {q}" for q in al.missing if q.split(".")[0] in matched]
    spec, _ = project_with_drops(gold_contract(gold), al, gen)
    impl, _ = restrict(gen.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, 3, 10)
    for v in res.violations:
        if not isinstance(v.constraint, NotNull):
            side = "gold rule not enforced" if v.direction == "too_weak" else "rule gold forbids"
            out.append(f"R {side}: {rule(v.constraint)}")
    out += ["R solver timeout"] * res.timeouts
    renamed = [f"{p}~{q}" for p, q in al.pairs if p.lower() != q.lower()]
    return out, renamed


def population(
    held_out: bool = False, v2: bool = False
) -> tuple[int, list[tuple[dict, list[str], list[str]]], int]:  # type: ignore[type-arg]
    """Return the number of split items, the strict failures with a schema, and items with none."""
    s = load_settings()
    tune = set(tune_ids(list(ITEMS), s.split_size, s.split_seed))
    fails, total, none = [], 0, 0
    for line in Path(f"results/{RUN}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if (rec["item_id"] in tune) == held_out:
            continue
        total += 1
        if not rec.get("final_schema"):
            none += 1
            continue
        gen = Schema.model_validate(rec["final_schema"])
        u, renamed = units(gen, ITEMS[rec["item_id"]].gold_schema, v2)
        if u:
            fails.append((rec, u, renamed))
    fails.sort(key=lambda f: f[0]["item_id"])
    return total, fails, none


def sample(
    n: int = N, seed: int = SEED, held_out: bool = False, v2: bool = False
) -> list[tuple[dict, list[str], list[str]]]:  # type: ignore[type-arg]
    return random.Random(seed).sample(population(held_out, v2)[1], n)


def write_pack(out: Path, picked: list[tuple[dict, list[str], list[str]]]) -> None:  # type: ignore[type-arg]
    """Write one section per item: text, gold, generated schema, and the error units."""
    lines = []
    for n, (rec, us, renamed) in enumerate(picked, 1):
        it = ITEMS[rec["item_id"]]
        lines += [f"## {n}. {it.item_id}", "", it.description, "", "GOLD:", *show(it.gold_schema),
                  "GEN:", *show(Schema.model_validate(rec["final_schema"])),
                  f"MATCHED UNDER OTHER NAME: {', '.join(renamed) or 'none'}",
                  "ERRORS:"]  # fmt: skip
        lines += [f"  {it.item_id}#{i} {u}" for i, u in enumerate(us)] + [""]
    out.write_text("\n".join(lines))
    k = sum(x.count("#") for x in lines if x.startswith("  "))
    print(f"{len(picked)} items, {k} units -> {out}")


if __name__ == "__main__":
    write_pack(Path(sys.argv[1] if len(sys.argv) > 1 else "results/summaries/t50_audit_pack.md"),
               sample())  # fmt: skip
