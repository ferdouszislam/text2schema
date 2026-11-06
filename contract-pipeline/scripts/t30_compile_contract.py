"""T30: compile each cached LLM contract straight to a schema (no schema call, no loop).

Run: source scripts/env.sh && uv run python scripts/t30_compile_contract.py RUN [RUN ...]
Keys become PRIMARY KEY (first primary key) or UNIQUE, inclusions become FOREIGN KEY when the
target is a key, not-nulls become NOT NULL. An FD whose left side determines its table is a
key and becomes UNIQUE; other FDs cannot be stated in SQL and are dropped. The schema is
scored like the pipeline output and compared, per item, with that run's final schema.
"""

import json
import sys
from pathlib import Path

from t2s.align import align
from t2s.config import load_settings
from t2s.data import rschema
from t2s.eval.metrics import contract_metrics
from t2s.llm import LLMClient
from t2s.model import Contract, Key, Schema, Table

S = load_settings()
ITEMS = {i.item_id: i for i in rschema.read_processed(S.data_dir / "processed" / "rschema.jsonl")}
EMBED = LLMClient(S).embed


def _table(c: Contract, name: str) -> Table:
    attrs = [a for a in c.attributes if a.table == name]
    cols = {a.name for a in attrs}
    keys = [k for k in c.keys if k.table == name and set(k.attrs) <= cols]
    keys += [Key(table=name, attrs=f.lhs, primary=False) for f in c.fds
             if f.table == name and _is_key(set(f.lhs) | set(f.rhs), cols, keys)]  # fmt: skip
    seen: list[set[str]] = []
    out: list[Key] = []
    for k in sorted(keys, key=lambda k: not k.primary):
        if set(k.attrs) in seen:
            continue
        seen.append(set(k.attrs))
        out.append(k.model_copy(update={"primary": k.primary and not any(o.primary for o in out)}))
    nns = [n for n in c.not_nulls if n.table == name and n.attr in cols]
    return Table(name=name, attributes=attrs, keys=out, not_nulls=nns)


def _is_key(lhs_rhs: set[str], cols: set[str], keys: list[Key]) -> bool:
    """An FD lhs -> rhs makes lhs a key when lhs and rhs cover the table or hold a key."""
    return cols <= lhs_rhs or any(set(k.attrs) <= lhs_rhs for k in keys)


def compile_contract(c: Contract) -> Schema:
    names = list(dict.fromkeys(a.table for a in c.attributes))
    tables = {n: _table(c, n) for n in names}
    for i in c.inclusions:
        src, dst = tables.get(i.from_table), tables.get(i.to_table)
        if src and dst and any(set(k.attrs) == set(i.to_attrs) for k in dst.keys):
            src.inclusions = [*src.inclusions, i]
    return Schema(tables=list(tables.values()))


def main(run: str) -> str:
    n = comp_pass = loop_pass = comp_full = loop_full = 0
    for line in Path(f"results/{run}.items.jsonl").read_text().splitlines():
        rec = json.loads(line)
        if not rec.get("contract") or not rec.get("final_schema"):
            continue
        gold = ITEMS[rec["item_id"]].gold_schema
        n += 1
        for gen, tag in ((compile_contract(Contract.model_validate(rec["contract"])), "c"),
                         (Schema.model_validate(rec["final_schema"]), "l")):  # fmt: skip
            m = contract_metrics(gen, gold, align(gen, gold, EMBED), 3, S.solver_timeout_s)
            if tag == "c":
                comp_pass += m["gold_pass_no_nn"]
                comp_full += m["gold_pass_full"]
            else:
                loop_pass += m["gold_pass_no_nn"]
                loop_full += m["gold_pass_full"]
    return (f"| {run} | {n} | {loop_pass / n:.3f} | {comp_pass / n:.3f} | "
            f"{loop_full / n:.3f} | {comp_full / n:.3f} |")  # fmt: skip


if __name__ == "__main__":
    rows = [main(r) for r in sys.argv[1:]]
    head = ["| run | items | loop no_nn | compiled no_nn | loop full | compiled full |",
            "|---|---|---|---|---|---|"]  # fmt: skip
    text = "\n".join(["# T30 compile the contract directly", "", *head, *rows, ""])
    Path("results/summaries/t30_compile_contract.md").write_text(text)
    print(text)
