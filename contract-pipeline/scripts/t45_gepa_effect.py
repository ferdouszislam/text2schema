"""T45: where the GEPA prompt helps, and how much of each schema is right.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t45_gepa_effect.py
Runs final-c5-base and final-c5-gepa, held-out and all items, content table matching,
errors count as fails. Per run:
  funnel: answered -> every gold column present -> no wrong non-NOT NULL rule -> strict
  rule level: per rule type, gold rules the schema enforces (1 - too weak / checked) and
     schema rules that gold allows (1 - too strong / checked), pooled over answered items
  attributes: precision and recall of columns
Per pair: for items that flip on strict, the cause of the fail in the losing run.
"""

import json
from collections import Counter
from pathlib import Path

from attr_prf import attr_prf
from t30_compile_contract import EMBED, ITEMS, mcnemar

from t2s.align import align
from t2s.config import load_settings
from t2s.eval.metrics import contract_metrics
from t2s.model import Schema
from t2s.run import tune_ids

RUNS = ["final-c5-base", "final-c5-gepa"]
TYPES = ["Key", "Inclusion", "FD", "NotNull"]
OUT = Path("results/summaries/t45_gepa_effect.md")


def item(rec: dict) -> dict:  # type: ignore[type-arg]
    if rec.get("status") == "error" or not rec.get("final_schema"):
        return {"answered": False, "complete": False, "rules": False, "strict": False}
    gen, gold = Schema.model_validate(rec["final_schema"]), ITEMS[rec["item_id"]].gold_schema
    al = align(gen, gold, EMBED, content=True)
    m = contract_metrics(gen, gold, al, 3, 10)
    p, r, _, _ = attr_prf(gen, gold, EMBED)
    return {"answered": True, "complete": not al.missing, "rules": bool(m["gold_pass_no_nn"]),
            "strict": bool(m["gold_pass_full"]), "p": p, "r": r, "m": m}  # fmt: skip


def cause(x: dict) -> str:  # type: ignore[type-arg]
    if not x["answered"]:
        return "no answer"
    if not x["complete"] and not x["rules"]:
        return "missing columns and wrong rule"
    return "missing columns" if not x["complete"] else "wrong rule"


def rule_rows(xs: list[dict]) -> list[str]:  # type: ignore[type-arg]
    ok = [x["m"] for x in xs if x["answered"]]
    rows = []
    for t in TYPES:
        g = sum(m["n_gold_checked"].get(t, 0) for m in ok)
        w = sum(m["too_weak"].get(t, 0) for m in ok)
        s = sum(m["n_schema_checked"].get(t, 0) for m in ok)
        st = sum(m["too_strong"].get(t, 0) for m in ok)
        rows.append(f"| {t} | {g} | {1 - w / max(g, 1):.3f} | {s} | {1 - st / max(s, 1):.3f} |")
    return rows


def run_block(run: str, xs: list[dict]) -> list[str]:  # type: ignore[type-arg]
    n, ans = len(xs), [x for x in xs if x["answered"]]
    f = [sum(x[k] for x in xs) for k in ("answered", "complete", "rules", "strict")]
    out = [f"### {run}", "", "| answered | all gold columns | no wrong rule (no_nn) | strict |",
           "|---|---|---|---|", "| " + " | ".join(f"{k} ({k / n:.3f})" for k in f) + " |", "",
           f"Column precision {sum(x['p'] for x in ans) / len(ans):.3f}, "
           f"recall {sum(x['r'] for x in ans) / len(ans):.3f} (mean over answered items)", "",
           "| rule type | gold rules checked | enforced | schema rules checked | allowed by gold |",
           "|---|---|---|---|---|"]  # fmt: skip
    return out + rule_rows(xs) + [""]


def flips(a: dict, b: dict, ids: list[str]) -> list[str]:  # type: ignore[type-arg]
    win = [i for i in ids if a[i]["strict"] and not b[i]["strict"]]
    lose = [i for i in ids if b[i]["strict"] and not a[i]["strict"]]
    out = [f"Strict: {RUNS[1]} only {len(win)}, {RUNS[0]} only {len(lose)}, "
           f"p = {mcnemar(len(win), len(lose)):.4f}", ""]  # fmt: skip
    for name, its, loser in ((f"{RUNS[1]} wins", win, b), (f"{RUNS[0]} wins", lose, a)):
        c = Counter(cause(loser[i]) for i in its)
        out.append(f"- {name}, cause of fail in the other run: "
                   + ", ".join(f"{k} {v}" for k, v in c.most_common()))  # fmt: skip
        out.append("  - wrong rule types there (items): " + types(loser, its))
    return [*out, ""]


def types(xs: dict, ids: list[str]) -> str:  # type: ignore[type-arg]
    c: Counter[str] = Counter()
    for i in ids:
        m = xs[i].get("m")
        for d in ("too_weak", "too_strong") if m and not xs[i]["rules"] else ():
            c.update(f"{t} {d.replace('_', ' ')}" for t in m[d] if t != "NotNull")
    return ", ".join(f"{k} {v}" for k, v in c.most_common()) or "none"


def main() -> None:
    tune = tune_ids(list(ITEMS), load_settings().split_size, load_settings().split_seed)
    res = {}
    for r in RUNS:
        recs = [json.loads(x) for x in Path(f"results/{r}.items.jsonl").read_text().splitlines()]
        res[r] = {rec["item_id"]: item(rec) for rec in recs}
    lines = ["# T45 GEPA effect and how much is right (content matching, errors fail)", ""]
    for split, keep in (("held-out", lambda i: i not in tune), ("all", lambda i: True)):
        ids = [i for i in res[RUNS[0]] if i in res[RUNS[1]] and keep(i)]
        lines += [f"## {split} ({len(ids)} items)", ""]
        for r in RUNS:
            lines += run_block(r, [res[r][i] for i in ids])
        lines += flips(res[RUNS[1]], res[RUNS[0]], ids)
    OUT.write_text("\n".join(lines))
    print("\n".join(lines))


if __name__ == "__main__":
    main()
