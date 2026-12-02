"""T85: the bounded Z3 check against an exact implication checker, and the effect of k.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t85_exact.py
The pairs are those of the strict score: the final-c5-gepa schema of each item (restricted to
the matched columns) against the gold contract in its names (T51 alignment), as in T50 units.
Part 1 (no nulls): every column of both sides gets NOT NULL. For each rule of one side (NOT
NULL rules left out), the exact checker (t2s.verify.exact: keys, FDs and unary inclusions,
finite databases) says whether the other side implies it. Z3 says the same when it finds no
database that meets the other side and breaks the rule. Z3 runs in six modes: exactly k rows
per table (the encoding of all runs before T85) and 0 to k rows ("live"), for k = 3, 4, 5.
A pair with an inclusion over two or more columns is outside the exact fragment and is counted.
Part 2 (with nulls, as scored): for each item, does the rule check of the strict score find a
difference? The report counts the items whose answer changes against exactly 3 rows.
No LLM calls: the alignment uses cached embeddings.
"""

import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS

from t2s.align import align, project_with_drops, restrict
from t2s.gold import gold_contract
from t2s.model import Attribute, Contract, NotNull, Schema
from t2s.verify.check import check_contracts
from t2s.verify.exact import OutsideFragment, Theory

MODES = [(k, live) for live in (False, True) for k in (3, 4, 5)]
Pair = tuple[Contract, Contract]


def pair(raw: dict) -> Pair | None:  # type: ignore[type-arg]
    """Return (schema rules, gold rules) on the matched columns, as the strict score uses them."""
    if not raw.get("final_schema"):
        return None
    gen, gold = Schema.model_validate(raw["final_schema"]), ITEMS[raw["item_id"]].gold_schema
    al = align(gen, gold, EMBED, content=True, v2=True)
    spec, _ = project_with_drops(gold_contract(gold), al, gen)
    impl, _ = restrict(gen.as_contract(), {p for p, _ in al.pairs})
    return impl, spec


def no_nulls(c: Contract, cols: list[Attribute]) -> Contract:
    """Return c over cols with NOT NULL on every column."""
    nn = [NotNull(table=a.table, attr=a.name) for a in cols]
    return c.model_copy(update={"attributes": cols, "not_nulls": nn})


def verdicts(impl: Contract, spec: Contract, k: int, live: bool) -> tuple[set[str], int]:
    """Return the rules that Z3 finds broken ("dir rule"), and the number of timeouts."""
    r = check_contracts(impl, spec, k, 10, live=live)
    return {f"{v.direction} {v.constraint!r}" for v in r.violations}, r.timeouts


def one(p: Pair) -> dict:  # type: ignore[type-arg]
    """Return the part 1 disagreements per mode and the part 2 verdict per mode of one pair."""
    impl, spec = p
    cols = list({a.qname: a for a in impl.attributes + spec.attributes}.values())
    real = [verdicts(impl, spec, k, lv)[0] for k, lv in MODES]
    out: dict = {"real": [(bool(v), any(" NotNull(" not in x for x in v)) for v in real]}  # type: ignore[type-arg]
    a, b = no_nulls(impl, cols), no_nulls(spec, cols)
    try:
        ta, tb = Theory(a), Theory(b)
    except OutsideFragment:
        return out | {"outside": True}
    rules = [("too_weak", r, ta) for r in b.constraints() if not isinstance(r, NotNull)]
    rules += [("too_strong", r, tb) for r in a.constraints() if not isinstance(r, NotNull)]
    exact = {f"{d} {r!r}": not th.implies(r) for d, r, th in rules}
    out["rules"], out["diff"], out["timeouts"] = len(exact), [], 0
    for k, lv in MODES:
        broken, t = verdicts(a, b, k, lv)
        out["timeouts"] += t
        out["diff"].append(sorted(x for x, e in exact.items() if e != (x in broken)))
    return out


def report(res: list[dict]) -> list[str]:  # type: ignore[type-arg]
    """Return the report lines."""
    inside = [r for r in res if "rules" in r]
    lines = [f"Items {len(res)}; outside the exact fragment (an inclusion over two or more "
             f"columns) {len(res) - len(inside)}; rules compared {sum(r['rules'] for r in inside)};"
             f" Z3 timeouts {sum(r['timeouts'] for r in inside)}.", "",
             "Part 1, no nulls: rules where Z3 and the exact checker disagree.", "",
             "| Z3 mode | rules that disagree | items with a disagreement |",
             "|---|---|---|"]  # fmt: skip
    for m, (k, lv) in enumerate(MODES):
        n = sum(len(r["diff"][m]) for r in inside)
        items = sum(bool(r["diff"][m]) for r in inside)
        lines.append(f"| {'0 to' if lv else 'exactly'} {k} rows | {n} | {items} |")
    kinds = Counter(x.split()[0] + " " + x.split()[1].split("(")[0]
                    for r in inside for x in r["diff"][0])  # fmt: skip
    lines += ["", f"Disagreements at exactly 3 rows, by direction and rule: {dict(kinds)}.", "",
              "Part 2, with nulls: items whose rule check finds a difference (any rule; any rule "
              "but NOT NULL, as in no_nn and the judge units).", "",
              "| Z3 mode | any rule | changed vs exactly 3 | not NOT NULL | changed vs exactly 3 |",
              "|---|---|---|---|---|"]  # fmt: skip
    for m, (k, lv) in enumerate(MODES):
        cells = [
            f"{sum(r['real'][m][j] for r in res)} | "
            f"{sum(r['real'][m][j] != r['real'][0][j] for r in res)}"
            for j in (0, 1)
        ]
        lines.append(f"| {'0 to' if lv else 'exactly'} {k} rows | {' | '.join(cells)} |")
    return lines


def main() -> list[str]:
    lines = Path("results/final-c5-gepa.items.jsonl").read_text().splitlines()
    recs = [json.loads(x) for x in lines]
    pairs = [p for p in map(pair, recs) if p]
    with ProcessPoolExecutor(8) as ex:
        res = list(ex.map(one, pairs, chunksize=4))
    examples = [x for r in res if "rules" in r for x in r["diff"][0]][:5]
    return [*report(res), "", "First disagreements at exactly 3 rows:", "",
            *[f"- {x}" for x in examples]]  # fmt: skip


if __name__ == "__main__":
    title = "# T85 exact implication against the bounded Z3 check: final-c5-gepa, all items"
    text = "\n".join([title,
                      "", *main()])  # fmt: skip
    Path("results/summaries/t85_exact.md").write_text(text + "\n")
    print(text)
