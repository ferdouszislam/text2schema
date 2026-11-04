"""T23: M5 sanity gates before the m5 tag. Run: source scripts/env.sh && uv run python
scripts/m5_gates.py. Writes results/summaries/m5_gates.json and prints one line per gate."""

import json
import sqlite3
import sys
from collections import Counter
from pathlib import Path

from t2s import log
from t2s.align import align, project_with_drops, restrict
from t2s.config import load_settings
from t2s.data import rschema
from t2s.ddl import to_ddl
from t2s.eval.sqlite_check import _pk_not_null, accepts, as_schema
from t2s.gold import gold_contract
from t2s.llm import LLMClient
from t2s.model import RunRecord
from t2s.verify.check import check, check_contracts

RUNS = {"C1": "full-c1", "C2-F1": "final-c2_f1", "C2-F2": "final-c2_f2",
        "C2-F3": "final-c2_f3", "C3": "final-c3", "C4": "full-c4"}  # fmt: skip
TRUNCATED = 7


def gate1(items: list[rschema.Item]) -> dict[str, object]:
    bad = [
        i.item_id for i in items if check(i.gold_schema, gold_contract(i.gold_schema), 3).violations
    ]
    return {"pass": not bad, "items": len(items), "with_violations": bad}


def gate2() -> dict[str, object]:
    c = json.loads(Path("results/summaries/full-c1.scores.json").read_text())["summary"]["contract"]
    rates = {k: c[k] for k in ("too_weak_rate", "too_strong_rate", "too_weak_rate_no_nn",
                               "too_strong_rate_no_nn")}  # fmt: skip
    return {"pass": all(v > 0 for v in rates.values()), **rates}


def _ddl_error(schema: object) -> str | None:
    conn = sqlite3.connect(":memory:")
    try:
        conn.execute("PRAGMA foreign_keys = ON")
        conn.executescript(to_ddl(_pk_not_null(schema)))  # type: ignore[arg-type]
        conn.execute("PRAGMA foreign_key_check")
        for (t,) in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall():
            conn.execute(f'SELECT * FROM "{t}"')
            conn.execute(f'PRAGMA foreign_key_list("{t}")')
        return None
    except sqlite3.DatabaseError as e:
        return str(e)
    finally:
        conn.close()


def gate3_4(
    items: dict[str, rschema.Item], embed: object
) -> tuple[dict[str, object], dict[str, float]]:
    agree, disagree, causes, coverage = Counter(), Counter(), Counter(), {}
    examples: list[dict[str, object]] = []
    for label, run_id in RUNS.items():
        rec = RunRecord.model_validate_json(Path(f"results/{run_id}.json").read_text())
        matched = total = 0
        for r in rec.items:
            gen, gold = r.final_schema, items[r.item_id].gold_schema
            total += len(gold.attributes())
            if gen is None:
                continue
            al = align(gen, gold, embed)  # type: ignore[arg-type]
            matched += len(al.pairs)
            spec, _ = project_with_drops(gold_contract(gold), al, gen)
            impl, _ = restrict(gen.as_contract(), {p for p, _ in al.pairs})
            schema = as_schema(impl)
            for v in check_contracts(impl, spec, 3, 10.0).violations:
                expected = v.direction == "too_weak"  # Z3: the schema accepts a too-weak instance
                if accepts(schema, v.instance) == expected:
                    agree[label] += 1
                    continue
                disagree[label] += 1
                cause = _ddl_error(schema) or "instance rejected or accepted by SQLite"
                cause = "foreign key mismatch" if "foreign key mismatch" in cause else cause[:60]
                causes[f"{label}: {v.direction} {type(v.constraint).__name__}: {cause}"] += 1
                if len(examples) < 5:
                    examples.append({"run": label, "item": r.item_id, "cause": cause,
                                     "direction": v.direction,
                                     "constraint": v.constraint.model_dump()})  # fmt: skip
        coverage[label] = matched / max(total, 1)
    g3 = {"pass": not sum(disagree.values()), "agree": dict(agree),
          "disagree": dict(disagree), "causes": dict(causes), "examples": examples}  # fmt: skip
    return g3, coverage


def _key(c: dict[str, list[dict[str, object]]]) -> list[str]:
    return sorted(
        json.dumps(v["constraint"], sort_keys=True) + str(v["direction"]) for v in c["violations"]
    )


def _inst(c: dict[str, list[dict[str, object]]]) -> list[str]:
    return sorted(json.dumps(v["instance"], sort_keys=True) for v in c["violations"])


def gate5() -> dict[str, object]:
    old = {json.loads(x)["item_id"]: json.loads(x)
           for x in Path("results/full-c2_f3.items.jsonl").read_text().splitlines()}  # fmt: skip
    new = {
        i["item_id"]: i for i in json.loads(Path("results/final-c2_f3.json").read_text())["items"]
    }
    same_c = same_i = n = 0
    for i, o in old.items():
        a, b = o["rounds"], new[i]["rounds"]
        if not a or not b or not a[0]["check"] or not b[0]["check"]:
            continue
        n += 1
        same_c += _key(a[0]["check"]) == _key(b[0]["check"])
        same_i += _inst(a[0]["check"]) == _inst(b[0]["check"])
    return {"pass": same_c == n and same_i == n, "round0_items": n,
            "same_violated_constraints": same_c, "same_counterexample_data": same_i}  # fmt: skip


def gate6() -> dict[str, object]:
    out: dict[str, object] = {}
    ids = None
    for label in ("C2-F1", "C2-F2", "C2-F3", "C4"):
        items = json.loads(Path(f"results/{RUNS[label]}.json").read_text())["items"]
        err = {i["item_id"] for i in items if i["status"] == "error"}
        s = json.loads(Path(f"results/summaries/{RUNS[label]}.scores.json").read_text())
        errs_pass = [i["item_id"] for i in s["items"] if i["status"] == "error"
                     and i.get("contract", {}).get("gold_pass_no_nn")]  # fmt: skip
        out[label] = {"errors": len(err), "status_shown": s["summary"]["status"].get("error", 0),
                      "same_ids": ids is None or err == ids,
                      "error_items_with_gold_pass_in_item_rows": len(errs_pass)}  # fmt: skip
        ids = err if ids is None else ids
    out["pass"] = all(v["errors"] == TRUNCATED and v["same_ids"] for v in out.values())  # type: ignore[union-attr]
    return out


def main() -> None:
    log.configure("warning")
    s = load_settings(None)
    items = rschema.read_processed(s.data_dir / "processed" / "rschema.jsonl")
    g3, coverage = gate3_4({i.item_id: i for i in items}, LLMClient(s).embed)
    gates = {"1 gold vs gold contract": gate1(items), "2 C1 rates nonzero": gate2(),
             "3 SQLite agrees with Z3": g3, "4 alignment coverage": coverage,
             "5 C2-F3 rerun matches crashed run": gate5(),
             "6 truncated contracts are failures": gate6()}  # fmt: skip
    Path("results/summaries/m5_gates.json").write_text(json.dumps(gates, indent=1))
    for name, g in gates.items():
        verdict = g.get("pass", "report") if isinstance(g, dict) else "report"
        print(f"gate {name}: {verdict}")
    json.dump(gates, sys.stdout, indent=1)


if __name__ == "__main__":
    main()
