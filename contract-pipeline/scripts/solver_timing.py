"""M3: report solver time per item at K = 2 and K = 3 on all gold schemas.

For each item, run the gold schema against its gold contract (all queries unsat), and a
mutated schema (first primary key dropped, one NOT NULL added) that gives sat queries in
both directions. Write results/summaries/m3_solver_time.json.
"""

import json
import statistics
from pathlib import Path

from t2s import log
from t2s.data import rschema
from t2s.gold import gold_contract
from t2s.model import NotNull, Schema
from t2s.verify.check import check


def mutate(s: Schema) -> Schema:
    """Drop the first primary key and add NOT NULL to one nullable column."""
    tables = list(s.tables)
    for i, t in enumerate(tables):
        nn = {n.attr for n in t.not_nulls}
        free = [a.name for a in t.attributes if a.name not in nn]
        if t.keys and free:
            extra = NotNull(table=t.name, attr=free[-1])
            tables[i] = t.model_copy(
                update={"keys": t.keys[1:], "not_nulls": [*t.not_nulls, extra]}
            )
            break
    return Schema(tables=tables)


def main() -> None:
    """Time the checks and write the summary."""
    log.configure("warning")
    items = rschema.read_processed(Path("data/processed/rschema.jsonl"))
    out: dict[str, object] = {"items": len(items)}
    for k in (2, 3):
        same, mut, viol, timeouts = [], [], [], 0
        for it in items:
            c = gold_contract(it.gold_schema)
            r1 = check(it.gold_schema, c, k)
            r2 = check(mutate(it.gold_schema), c, k)
            assert r1.passed, it.item_id
            same.append(r1.solver_time_s)
            mut.append(r2.solver_time_s)
            viol.append(len(r2.violations))
            timeouts += r1.timeouts + r2.timeouts
        out[f"k{k}"] = {
            "gold_mean_s": statistics.mean(same), "gold_max_s": max(same),
            "mutated_mean_s": statistics.mean(mut), "mutated_max_s": max(mut),
            "mutated_mean_violations": statistics.mean(viol), "timeouts": timeouts,
        }  # fmt: skip
    path = Path("results/summaries/m3_solver_time.json")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
