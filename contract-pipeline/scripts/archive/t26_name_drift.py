"""T26: contract-to-schema name drift: contract rules that round 0 cannot check.

Run: uv run python scripts/archive/t26_name_drift.py
A contract rule is unchecked when alignment cannot map its columns to the generated schema
(a "missing in generated schema" line in round 0's dropped list). NotNull is left out.
"""

import json
from pathlib import Path

RUNS = ["tune-base", "tune-t8-reason", "tune-t11-names", "tune-t15-reason-cite", "tune-t16-cite"]
OUT = Path("results/summaries/t26_name_drift.md")


def drift(run: str) -> str:
    n = rules = unchecked = rules_nn = unchecked_nn = 0
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        x = json.loads(line)
        c = x.get("contract")
        if not c:
            continue
        n += 1
        rules += sum(len(c.get(f, [])) for f in ("keys", "fds", "inclusions"))
        rules_nn += len(c.get("not_nulls", []))
        dropped = [d for d in ((x.get("rounds") or [{}])[0].get("dropped") or [])
                   if "missing in generated" in d]  # fmt: skip
        unchecked += sum("NotNull" not in d for d in dropped)
        unchecked_nn += sum("NotNull" in d for d in dropped)
    every = (unchecked + unchecked_nn) / max(rules + rules_nn, 1)
    return (
        f"| {run} | {n} | {rules} | {unchecked} | {unchecked / max(rules, 1):.1%} | {every:.1%} |"
    )


if __name__ == "__main__":
    lines = ["# T26 contract-to-schema name drift (round 0, tuning split)", "",
             "| run | items with a contract | non-NotNull rules | unchecked | share |"
             " share, all rules |",
             "|---|---|---|---|---|---|", *(drift(r) for r in RUNS)]  # fmt: skip
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
