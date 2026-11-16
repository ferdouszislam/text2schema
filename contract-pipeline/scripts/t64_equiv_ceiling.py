"""T64: ceiling of a metric that passes an item modulo proved design equivalence.

Run: PYTHONPATH=scripts uv run python scripts/t64_equiv_ceiling.py
No LLM calls and no prover: the audit labels alone. A perfect equivalence prover can excuse an
error unit that is a matcher miss (SCORER) or another valid design (CONV). It cannot excuse a
gold element that the text does not support (GOLD): no transformation of the generated schema
gives it. Each row adds one class of excused units; an item passes when all its units are
excused. Truth: the audit verdict (no MISS and no WRONG unit). Items: the audited strict
failures, tuning (T50, 30 items) and held-out (T53, 60 items). For comparison on the held-out
items: the rubric judge (T55) has accuracy 0.87 and kappa 0.68; word matching (T54) kappa 0.25.
"""

import json
from pathlib import Path

from t54_semantic import kappa, truth

FILES = {"tuning": "data/audit/t50_labels.jsonl", "held-out": "data/audit/t53_labels.jsonl"}
STEPS = (("matcher misses (SCORER)", lambda k, lab: lab == "SCORER"),
         ("+ other key (CONV, PK and UNIQUE rules)",
          lambda k, lab: lab == "CONV" and k in ("PK", "UQ")),
         ("+ other foreign key (CONV, FK rules)", lambda k, lab: lab == "CONV" and k == "FK"),
         ("+ other tables (CONV, table units)", lambda k, lab: lab == "CONV" and k == "T"),
         ("+ other columns (CONV, column units)", lambda k, lab: lab == "CONV" and k == "C"),
         ("+ gold rules without support (GOLD, rule units)",
          lambda k, lab: lab == "GOLD" and k in ("PK", "UQ", "FK")))  # fmt: skip


def kind(error: str) -> str:
    """Return T, C, or the rule kind (PK, UQ, FK) of one error unit."""
    return error.split(": ")[1].split()[0] if error.startswith("R ") else error.split()[0]


def rows(split: str, path: str) -> list[str]:
    units: dict[str, list[tuple[str, str]]] = {}
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        units.setdefault(r["unit"].split("#")[0], []).append((kind(r["error"]), r["label"]))
    want, out, ok = truth(path), [], []
    for name, test in STEPS:
        ok.append(test)
        got = {i: all(any(t(k, lab) for t in ok) for k, lab in u) for i, u in units.items()}
        pairs = [(want[i], got[i]) for i in units]
        out.append(f"| {split} | {name} | {len(units)} | {sum(want.values())} | "
                   f"{sum(got.values())} | {sum(a == b for a, b in pairs) / len(pairs):.2f} | "
                   f"{kappa(pairs):.2f} |")  # fmt: skip
    return out


if __name__ == "__main__":
    text = "\n".join(["# T64 ceiling of pass modulo design equivalence (audit labels only)", "",
                      "| split | excused units (cumulative) | items | audit correct | pass "
                      "| accuracy | kappa |", "|---|---|---|---|---|---|---|",
                      *[x for s, p in FILES.items() for x in rows(s, p)], ""])  # fmt: skip
    Path("results/summaries/t64_equiv_ceiling.md").write_text(text)
    print(text)
