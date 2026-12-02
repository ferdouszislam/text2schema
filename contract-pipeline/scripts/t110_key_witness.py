"""T110: Z3 key witnesses. Z3 shows the model two rows; the model says if the text allows them.

Run: source scripts/env.sh && PYTHONPATH=scripts:src uv run python scripts/t110_key_witness.py [N]
Input: the frozen C5-GEPA contracts (results/final-c5-gepa.items.jsonl), tuning split only
(T46: on held-out, 22% of key errors are a gold key that we dropped, usually a composite key of
an event table replaced by an ID).
Candidate. For a table with at least one foreign-key column and a one-column primary key that the
text does not name (an added ID), the candidate key is its foreign-key
columns plus its date and time columns, when that set has two or more columns and is not the
primary key. Example: sales_record(sales_id PK, customer_id FK, product_id FK, sale_date) gets
(customer_id, product_id, sale_date).
Witness. The alternative contract makes the candidate the primary key and keeps the old primary
key as UNIQUE. Z3 (the two-sided check, k=3) finds an instance that the contract accepts and the
alternative rejects: rows of the table that agree on the candidate and satisfy every other
constraint, with the rows of the tables they reference.
Judge. The model that wrote the contract (settings model) reads the text and the rows and answers
whether a correct database can hold them. NO adopts the alternative; YES keeps the contract.
Variants scored (strict, no_nn, PK and FK accuracy against gold, t57 scores): base (the frozen
schema), always (every candidate adopted, no judge), judged. Paired exact McNemar on strict and
on PK accuracy, base against each variant.
Writes results/summaries/t110_key_witness.md and t110_key_witness.jsonl (one row per candidate).
"""

import json
import re
import statistics
import sys
from pathlib import Path

from t30_compile_contract import ITEMS, S, mcnemar
from t57_z3_value import scores
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.compile import compile_contract
from t2s.llm import LLMClient
from t2s.model import Contract, Key
from t2s.run import tune_ids
from t2s.verify.check import check_contracts

RUN = Path("results/final-c5-gepa.items.jsonl")
OUT = Path("results/summaries/t110_key_witness")
VERSION = "t110-key-witness-v1"
CLIENT = LLMClient(S)
_TIME = re.compile(r"(date|time|day|month|year|period|_at$)", re.I)
PROMPT = """You check a database design against its requirements.

Requirements:
{text}

Table {table} has these columns: {cols}.
Here are rows that the design allows (numbers stand for values; equal numbers are equal values):
{rows}
In these rows, two rows of {table} have the same {cand}.

Can a correct database for these requirements hold two rows of {table} with the same {cand}?
Answer YES if the requirements allow that (for example, the same combination can repeat).
Answer NO if each combination of {cand} identifies exactly one row of {table}.
Write YES or NO on the first line, then one sentence why."""


def in_text(col: str, text: str) -> bool:
    """Return True when the text names the column: its words, in order, ignoring case."""
    words = re.sub(r"([a-z0-9])([A-Z])", r"\1 \2", col).replace("_", " ").lower().split()
    return bool(words) and re.search(r"\W+".join(map(re.escape, words)), text.lower()) is not None


def candidates(c: Contract, text: str) -> list[tuple[str, list[str]]]:
    """Return (table, candidate key columns) for each table that gets a candidate.

    Only a table whose primary key is one column that the text does not name (an ID that the
    model added, like sales_id) gets a candidate; a key the text names is kept (smoke test:
    order_number, named in the text, is the gold key).
    """
    out = []
    for t in dict.fromkeys(a.table for a in c.attributes):
        fk = {x for i in c.inclusions if i.from_table == t for x in i.from_attrs}
        times = {a.name for a in c.attributes if a.table == t and (a.dtype == "date" or
                 _TIME.search(a.name))}  # fmt: skip
        cand = sorted(fk | times)
        pk = next((k.attrs for k in c.keys if k.table == t and k.primary), [])
        if (
            fk
            and len(cand) >= 2
            and len(pk) == 1
            and pk[0] not in cand
            and not in_text(pk[0], text)
        ):
            out.append((t, cand))
    return out


def adopt(c: Contract, table: str, cand: list[str]) -> Contract:
    """Return the contract with cand as the primary key of table; the old one becomes UNIQUE."""
    keys = [k.model_copy(update={"primary": False}) if k.table == table else k for k in c.keys]
    return c.model_copy(update={"keys": [Key(table=table, attrs=cand, primary=True), *keys]})


def witness(c: Contract, alt: Contract, table: str) -> dict[str, list[dict[str, int]]] | None:
    """Return Z3's rows that c accepts and alt rejects on the new key of table, or None."""
    res = check_contracts(c, alt, S.bound_k, S.solver_timeout_s)
    for v in res.violations:
        k = v.constraint
        if v.direction == "too_weak" and isinstance(k, Key) and k.table == table and k.primary:
            return v.instance.rows
    return None


def render(rows: dict[str, list[dict[str, int]]]) -> str:
    out = []
    for t, rs in rows.items():
        if rs:
            cols = list(rs[0])
            out.append(f"{t}({', '.join(cols)})")
            out += ["  (" + ", ".join(str(r[c]) for c in cols) + ")" for r in rs]
    return "\n".join(out)


def judge(text: str, c: Contract, table: str, cand: list[str], rows: str) -> tuple[str, str]:
    cols = ", ".join(a.name for a in c.attributes if a.table == table)
    p = PROMPT.format(text=text, table=table, cols=cols, rows=rows, cand=", ".join(cand))
    ans = CLIENT.complete(p, VERSION, "judge").content.strip()
    first = ans.split("\n", 1)[0].upper()
    return ("NO" if "NO" in first and "YES" not in first else "YES"), ans


def score(c: Contract, iid: str) -> list[float]:
    return scores(compile_contract(c).model_dump(), iid)


def main(limit: int | None) -> None:
    tune = tune_ids(list(ITEMS), S.split_size, S.split_seed)
    recs = [json.loads(x) for x in RUN.read_text().splitlines() if x]
    recs = [r for r in recs if r["item_id"] in tune][:limit]
    rows_out, per = [], {"base": [], "always": [], "judged": []}
    for r in tqdm(recs, desc="t110 items"):
        iid = r["item_id"]
        if not r.get("contract") or r.get("status") == "error":
            for v in per.values():
                v.append([0.0] * 4)
            continue
        c = Contract.model_validate(r["contract"])
        always, judged = c, c
        for table, cand in candidates(c, ITEMS[iid].description):
            alt = adopt(c, table, cand)
            w = witness(c, alt, table)
            verdict, why = ("YES", "no witness") if w is None else judge(
                ITEMS[iid].description, c, table, cand, render(w))  # fmt: skip
            always = adopt(always, table, cand)
            if verdict == "NO":
                judged = adopt(judged, table, cand)
            rows_out.append({"item": iid, "table": table, "cand": cand, "witness": w,
                             "verdict": verdict, "answer": why})  # fmt: skip
        per["base"].append(score(c, iid))
        per["always"].append(score(always, iid))
        per["judged"].append(score(judged, iid))
    n = len(per["base"])
    names = ("strict", "no_nn", "PK acc", "FK acc")
    lines = [f"# T110 Z3 key witnesses (C5-GEPA contracts, tuning split, {n} items)", "",
             f"Candidates: {len(rows_out)} in {len({x['item'] for x in rows_out})} items. "
             f"Judge NO (adopt): {sum(x['verdict'] == 'NO' for x in rows_out)}; "
             f"no witness: {sum(x['witness'] is None for x in rows_out)}. Judge model: {S.model}.",
             "", "| variant | " + " | ".join(names) + " |", "|---|---|---|---|---|"]  # fmt: skip
    for v, xs in per.items():
        lines.append(f"| {v} | " + " | ".join(
            f"{statistics.mean(x[k] for x in xs):.3f}" for k in range(4)) + " |")  # fmt: skip
    lines += ["", "| base against | metric | lost | gained | McNemar p |", "|---|---|---|---|---|"]
    for v in ("always", "judged"):
        for k, m in ((0, "strict"), (2, "PK acc")):
            b = sum(x[k] > y[k] for x, y in zip(per["base"], per[v], strict=True))
            g = sum(y[k] > x[k] for x, y in zip(per["base"], per[v], strict=True))
            lines.append(f"| {v} | {m} | {b} | {g} | {mcnemar(b, g):.4f} |")
    OUT.with_suffix(".md").write_text("\n".join([*lines, ""]))
    OUT.with_suffix(".jsonl").write_text("".join(json.dumps(x) + "\n" for x in rows_out))
    print("\n".join(lines))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
