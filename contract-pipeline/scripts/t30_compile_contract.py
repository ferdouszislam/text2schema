"""T30: compile each cached LLM contract straight to a schema (no schema call, no loop).

Run: source scripts/env.sh && uv run python scripts/t30_compile_contract.py RUN [RUN ...]
The compiler is t2s.compile.compile_contract (configuration C5). The schema is
scored like the pipeline output and compared, per item, with that run's final schema.
"""

import json
import sys
from math import comb
from pathlib import Path

from t2s.align import align
from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.data import rschema
from t2s.eval.metrics import contract_metrics
from t2s.llm import LLMClient
from t2s.model import Contract, Schema

S = load_settings()
ITEMS = {i.item_id: i for i in rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl")}
EMBED = LLMClient(S).embed


def mcnemar(b: int, c: int) -> float:
    """Return the two-sided exact McNemar p value for b and c discordant pairs."""
    n, k = b + c, min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0


def main(run: str) -> tuple[str, str]:
    """Return the table row and the paired-test line of one run."""
    comp: list[tuple[bool, bool]] = []
    loop: list[tuple[bool, bool]] = []
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if not rec.get("contract") or not rec.get("final_schema"):
            continue
        gold = ITEMS[rec["item_id"]].gold_schema
        for gen, out in ((compile_contract(Contract.model_validate(rec["contract"])), comp),
                         (Schema.model_validate(rec["final_schema"]), loop)):  # fmt: skip
            m = contract_metrics(gen, gold, align(gen, gold, EMBED), 3, S.solver_timeout_s)
            out.append((bool(m["gold_pass_no_nn"]), bool(m["gold_pass_full"])))
    n = len(comp)
    rate = [sum(x[j] for x in xs) / n for xs in (loop, comp) for j in (0, 1)]
    row = f"| {run} | {n} | {rate[0]:.3f} | {rate[2]:.3f} | {rate[1]:.3f} | {rate[3]:.3f} |"
    tests = []
    for j, name in ((0, "no_nn"), (1, "full")):
        b = sum(c[j] and not lo[j] for c, lo in zip(comp, loop, strict=True))
        c_ = sum(lo[j] and not c[j] for c, lo in zip(comp, loop, strict=True))
        tests.append(f"{name}: compiled only {b}, loop only {c_}, p = {mcnemar(b, c_):.4f}")
    return row, f"- {run}: " + "; ".join(tests)


if __name__ == "__main__":
    res = [main(r) for r in sys.argv[1:]]
    head = ["| run | items | loop no_nn | compiled no_nn | loop full | compiled full |",
            "|---|---|---|---|---|---|"]  # fmt: skip
    rows, tests = [r for r, _ in res], [t for _, t in res]
    parts = ["# T30 compile the contract directly", "", *head, *rows, ""]
    parts += ["Paired exact McNemar, compiled vs loop:", "", *tests, ""]
    text = "\n".join(parts)
    Path("results/summaries/t30_compile_contract.md").write_text(text)
    print(text)
