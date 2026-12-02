"""T92: normal-form violation metric of a schema, on the two splits.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t92_nf_metric.py
The metric of one schema uses no gold schema and is the same procedure for each system:
  1. One model call lists the FDs inside the tables of THIS schema that do not start from the
     primary key (prompts/fds.txt, the call of T75; answers are cached).
  2. The name filter of T91 (t91_normal.named, frozen) leaves out the FDs that the names do
     not support.
  3. No model: the exact check of t2s.normal finds each table that is not in BCNF and each
     table that is not in 3NF under its keys and these FDs.
The systems: gold (the gold schema of the item; it shows what the metric says about a design
that a person made), base (the stored C5-GEPA contract), nf_named (base after the Z3 repair of
T91; the FDs are listed again on the repaired schema, so new tables are checked too).
An item with no stored contract is left out of base and nf_named. The paired exact McNemar
test compares "the schema has a table that is not in 3NF" between base and nf_named.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
import t75_normal as t75
import t91_normal as t91
from t30_compile_contract import ITEMS, mcnemar
from t58_conventions import contracts
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.model import Contract
from t2s.normal import not_in

SYSTEMS = ("gold", "base", "nf_named")
Row = tuple[int, int, int, int]  # tables, FDs, tables not in BCNF, tables not in 3NF


def design(system: str, iid: str, c: Contract | None) -> Contract | None:
    """Return the contract of the system for the item."""
    if system == "gold":
        return ITEMS[iid].gold_schema.as_contract(source="gold")
    return t91.step(iid, c, by_name=True) if c and system == "nf_named" else c


def measure(system: str, iid: str, c: Contract | None) -> Row | None:
    """Return the counts of the metric for one item; None when the system has no contract."""
    d = design(system, iid, c)
    if d is None:
        return None
    fds = [g for f in t75.listed(iid, d) if (g := t91.named(d, f))]
    tables = len({a.table for a in d.attributes})
    return tables, len(fds), len(not_in(d, fds, "bcnf")), len(not_in(d, fds, "3nf"))


def table(split: str, ks: dict[str, Contract | None]) -> list[str]:
    """Return the report lines of one split."""
    out = [f"## {split} split, {len(ks)} items", "",
           "| schemas | with a schema | FDs after the filter | schemas with a table not in BCNF "
           "| schemas with a table not in 3NF | tables not in 3NF / tables |",
           "|---|---|---|---|---|---|"]  # fmt: skip
    bad: dict[str, dict[str, bool]] = {}
    for s in SYSTEMS:
        with ThreadPoolExecutor(8) as ex:
            got = list(tqdm(ex.map(lambda i, s=s: measure(s, i, ks[i]), ks),
                            total=len(ks), desc=f"{split} {s}"))  # fmt: skip
        rows = {i: r for i, r in zip(ks, got, strict=True) if r}
        n = len(rows)
        b, t3 = (sum(r[k] > 0 for r in rows.values()) for k in (2, 3))
        bad[s] = {i: r[3] > 0 for i, r in rows.items()}
        out.append(f"| {s} | {n} | {sum(r[1] for r in rows.values())} | {b} ({b / n:.3f}) "
                   f"| {t3} ({t3 / n:.3f}) | {sum(r[3] for r in rows.values())} / "
                   f"{sum(r[0] for r in rows.values())} |")  # fmt: skip
    lost = sum(bad["nf_named"][i] and not v for i, v in bad["base"].items())
    won = sum(v and not bad["nf_named"][i] for i, v in bad["base"].items())
    return [*out, "", f"base against nf_named, schema has a table not in 3NF: removed in {won}, "
            f"added in {lost}, p = {mcnemar(lost, won):.4f}.", ""]  # fmt: skip


if __name__ == "__main__":
    tune = contracts(loop.RUN)
    recs = [json.loads(x) for x in Path(f"results/{loop.RUN}.items.jsonl").read_text().splitlines()]
    held = {r["item_id"]: Contract.model_validate(r["contract"]) if r.get("contract") else None
            for r in recs if r["item_id"] not in tune}  # fmt: skip
    text = "\n".join(["# T92 normal-form violation metric (FDs listed on each schema, name "
                      f"filter of T91): {loop.RUN}", "",
                      *table("tuning", tune), *table("held-out", held)])  # fmt: skip
    Path("results/summaries/t92_nf_metric.md").write_text(text)
    print(text)
