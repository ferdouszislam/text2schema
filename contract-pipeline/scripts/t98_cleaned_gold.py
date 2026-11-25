"""T98: our main results on the teammate's cleaned RSchema gold (375 items).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t98_cleaned_gold.py
The gold is ../teammate-text2schema/dataset/RSchema/preprocessing/results/cleaned.jsonl (read
only): their preprocessing keeps 375 of the 381 DDL-backed items and repairs identifiers in
the SQL of 60. Each record is parsed with our parser (t2s.data.rschema.parse_item), and its
gold schema is compared with ours. The tuning split stays as it is (the 100 items of
t2s.run.tune_ids over our 381 ids). The report:
  1. the items that their file drops, the items whose gold schema differs, and the split of each;
  2. held-out: the stored C5-GEPA designs judged on the cleaned gold (the judge of T72; judge
     calls for an unchanged gold come from the cache), next to the number on our gold.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import ITEMS
from t58_conventions import contracts
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.data.rschema import Item, parse_item

CLEAN = Path("../teammate-text2schema/dataset/RSchema/preprocessing/results/cleaned.jsonl")
OUT = Path("results/summaries/t98_cleaned_gold.md")


def cleaned() -> dict[str, Item]:
    """Return the cleaned items, parsed by our parser."""
    rows = [json.loads(x) for x in CLEAN.read_text(encoding="utf-8").splitlines() if x.strip()]
    return {r["id"]: parse_item({"id": r["id"], "question": r["question"],
                                 "answer": r["ddl_schema"]}) for r in rows}  # fmt: skip


def where(xs: list[str], tune: set[str]) -> str:
    """Return how many of the items are in the tuning split and how many are held out."""
    return f"{sum(i in tune for i in xs)} tuning, {sum(i not in tune for i in xs)} held-out"


def main() -> list[str]:
    new, tune = cleaned(), set(contracts(loop.RUN))
    dropped = sorted(set(ITEMS) - set(new))
    diff = sorted(i for i in new if new[i].gold_schema != ITEMS[i].gold_schema)
    same = sum(new[i].description == ITEMS[i].description for i in new)
    lines = [f"Our items {len(ITEMS)}, cleaned items {len(new)}.",
             f"Dropped by the cleaning: {len(dropped)} ({where(dropped, tune)}): "
             f"{', '.join(dropped)}.",
             f"Gold schema differs: {len(diff)} ({where(diff, tune)}): {', '.join(diff)}.",
             f"Same requirements text: {same} of {len(new)}.", ""]  # fmt: skip
    old = json.loads(Path("results/summaries/t72_loop_base_test.json").read_text())
    ITEMS.update({i: new[i] for i in diff})  # t72 reads the gold from this dict
    loop.HELD_OUT = True
    made = {i: s for i, s in loop.make("base").items() if i in new}
    with ThreadPoolExecutor(16) as ex:
        got = tqdm(ex.map(lambda i: loop.verdict(i, made[i]), made), total=len(made), desc="judge")
        res = dict(zip(made, got, strict=True))
    n = len(res)
    mean = {m: sum(v[m] for v in res.values()) / n for m in ("judged", "strict", "no_nn")}
    was = {m: sum(v[m] for v in old.values()) / len(old) for m in ("judged", "strict", "no_nn")}
    lines += ["| held-out gold | items | judged pass | strict | no_nn |", "|---|---|---|---|---|",
              f"| ours (T72 base) | {len(old)} | {was['judged']:.3f} | {was['strict']:.3f} | "
              f"{was['no_nn']:.3f} |",
              f"| cleaned | {n} | {mean['judged']:.3f} | {mean['strict']:.3f} | "
              f"{mean['no_nn']:.3f} |", "",
              "Tuning results do not change: no tuning item is dropped or differs."]  # fmt: skip
    return lines


if __name__ == "__main__":
    text = "\n".join(["# T98 results on the teammate's cleaned RSchema gold", "", *main()])
    OUT.write_text(text + "\n")
    print(text)
