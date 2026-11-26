"""T31: rules of the LLM contract that the compiled DDL cannot state, checked against gold.

Run: source scripts/env.sh && uv run python scripts/archive/t31_gaps.py RUN
Z3 checks the compiled schema against its contract (translation validation). Each contract
rule that the schema does not enforce is a gap. For each gap, score_contract on a contract
with that one rule tells whether gold implies it (no "extra" error) or not.
"""

import json
import sys
from collections import Counter
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS, compile_contract

from t2s.align import align
from t2s.eval.contract_score import score_contract
from t2s.loop import contract_tables
from t2s.model import FD, Contract, Inclusion
from t2s.verify.check import check_contracts


def one_rule(c: Contract, r: FD | Inclusion) -> Contract:
    field = "fds" if isinstance(r, FD) else "inclusions"
    return Contract(attributes=c.attributes, source="llm", **{field: [r]})


def _aligned(c: Contract, r: FD | Inclusion, item_id: str) -> bool:
    """Return True when every column of the rule has a gold match."""
    al = align(contract_tables(c), ITEMS[item_id].gold_schema, EMBED)
    matched = {p for p, _ in al.pairs}
    if isinstance(r, FD):
        cols = {f"{r.table}.{a}" for a in [*r.lhs, *r.rhs]}
    else:
        cols = {f"{r.from_table}.{a}" for a in r.from_attrs} | {
            f"{r.to_table}.{a}" for a in r.to_attrs
        }
    return cols <= matched


def main(run: str) -> str:
    n = proved = 0
    gaps: Counter[str] = Counter()
    in_gold: Counter[str] = Counter()
    unchecked: Counter[str] = Counter()
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if not rec.get("contract"):
            continue
        c = Contract.model_validate(rec["contract"])
        res = check_contracts(compile_contract(c).as_contract(), c, 3, 10)
        n += 1
        proved += not res.violations and not res.timeouts
        for v in res.violations:
            kind = type(v.constraint).__name__
            gaps[kind] += 1
            if not _aligned(c, v.constraint, rec["item_id"]):
                unchecked[kind] += 1
                continue
            s = score_contract(one_rule(c, v.constraint), ITEMS[rec["item_id"]].gold_schema, EMBED)  # type: ignore[arg-type]
            in_gold[kind] += not s.extra
    lines = [f"# T31 translation validation gaps ({run})", "",
             f"Items: {n}; compiled DDL proved equal to its contract (k = 3): {proved}", "",
             "| rule type | not stated by the DDL | columns not in gold | implied by gold |",
             "|---|---|---|---|"]  # fmt: skip
    lines += [f"| {k} | {gaps[k]} | {unchecked[k]} | {in_gold[k]} |" for k in sorted(gaps)]
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    text = main(sys.argv[1])
    Path("results/summaries/t31_gaps.md").write_text(text)
    print(text)
