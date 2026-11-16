"""T84: why C5-base passes the rubric judge more often than C5-GEPA on the held-out split.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t84_base_gepa.py
For each held-out item, the frozen rubric judge (T72 verdict) judges the stored schema of
final-c5-base and of final-c5-gepa. A failed unit is "MISS T" (a gold table is missing),
"MISS C" (a gold column is missing) or "WRONG R" (a rule is wrong). The report counts the
failed units of each kind in each run, on all items and on the items where only one run passes.
"""

import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import mcnemar

from t2s.model import Schema

RUNS = ("final-c5-base", "final-c5-gepa")


def schemas(run: str, ids: set[str]) -> dict[str, Schema | None]:
    """Return the stored final schema of each held-out item of the run (None on error)."""
    out: dict[str, Schema | None] = {}
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        r = json.loads(line)
        if r["item_id"] in ids:
            ok = r.get("status") != "error" and r.get("final_schema")
            out[r["item_id"]] = Schema.model_validate(r["final_schema"]) if ok else None
    return out


def kinds(bad: list[str]) -> Counter[str]:
    """Return the number of failed units of each kind ("MISS T", "MISS C", "WRONG R", ...).

    A wrong rule is "WRONG R strong" (gold forbids it) or "WRONG R weak" (a gold rule is not
    enforced).
    """
    side = {"forbids": " strong", "enforced": " weak"}
    return Counter(" ".join(b.split()[:2]) + next((v for k, v in side.items() if k in b), "")
                   for b in bad)  # fmt: skip


def main() -> list[str]:
    loop.HELD_OUT = True
    ids = set(loop.make("base"))
    pairs = [(r, i, s) for r in RUNS for i, s in schemas(r, ids).items()]
    with ThreadPoolExecutor(16) as ex:
        vs = list(ex.map(lambda p: loop.verdict(p[1], p[2]), pairs))
    got: dict[str, dict[str, dict]] = {r: {} for r in RUNS}  # type: ignore[type-arg]
    for (r, i, _), v in zip(pairs, vs, strict=True):
        got[r][i] = v
    b, g = (got[r] for r in RUNS)
    only = {r: [i for i in ids if got[r][i]["judged"] > got[o][i]["judged"]]
            for r, o in (RUNS, RUNS[::-1])}  # fmt: skip
    n = len(ids)
    lines = [f"Items {n}. Judged pass: base {sum(b[i]['judged'] for i in ids) / n:.3f}"
             f", gepa {sum(g[i]['judged'] for i in ids) / n:.3f}; only base passes "
             f"{len(only[RUNS[0]])}, only gepa passes {len(only[RUNS[1]])}, p = "
             f"{mcnemar(len(only[RUNS[0]]), len(only[RUNS[1]])):.4f}.", "",
             "| items | run | failed units by kind |", "|---|---|---|"]  # fmt: skip
    for name, sel in (("all", ids), ("only base passes", only[RUNS[0]]),
                      ("only gepa passes", only[RUNS[1]])):  # fmt: skip
        for r in RUNS:
            c = sum((kinds(got[r][i]["bad"]) for i in sel), Counter[str]())
            lines.append(f"| {name} | {r} | {dict(c.most_common())} |")
    return lines


if __name__ == "__main__":
    text = "\n".join(["# T84 C5-base against C5-GEPA on the rubric judge, held-out split", "",
                      *main()])  # fmt: skip
    Path("results/summaries/t84_base_gepa.md").write_text(text + "\n")
    print(text)
