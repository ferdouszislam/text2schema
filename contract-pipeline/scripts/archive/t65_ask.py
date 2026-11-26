"""T65: upper bound of clarifying questions on disputed tables, tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t65_ask.py
The 5 sampled C5-GEPA contracts of T62 (cached) give, for each table name, the designs that
the samples propose: its columns, keys and foreign keys, or no such table. A table is
disputed when the samples propose more than one design. One question shows the designs of
one disputed table; the oracle (gold) picks the design that scores best in the schema built
so far (strict, then no_nn, then the paper table F1, attribute F1, pk_tab and fk_tab with
exact and substring names). Start: sample 0. One pass over the disputed tables, in order.
A foreign key to a table or column that the built schema does not have is removed.
Variants: sample0; ask (the built schema); oracle (best whole sample, T62). This is an upper
bound: a real user answers from intent, not from gold.
"""

from pathlib import Path

from t30_compile_contract import ITEMS
from t57_z3_value import NONE, scores
from t58_conventions import contracts
from t59_coverage import table
from t62_consensus import RUN, SIM, K, sample

from t2s.compile import compile_contract
from t2s.eval.rschema_metric import plain, rschema_scores
from t2s.model import Schema, Table


def build(tabs: dict[str, Table | None]) -> Schema:
    """Return the schema of the chosen tables, without foreign keys that point nowhere."""
    have = {t.name: {a.name for a in t.attributes} for t in tabs.values() if t}
    return Schema(tables=[
        t.model_copy(update={"inclusions": [i for i in t.inclusions
                                            if set(i.to_attrs) <= have.get(i.to_table, set())]})
        for t in tabs.values() if t])  # fmt: skip


def value(s: Schema, iid: str) -> tuple[float, ...]:
    r = rschema_scores(s, ITEMS[iid].gold_schema, NONE)
    return (*scores(s.model_dump(), iid)[:2], sum(r[m] for m in SIM))


def ask(ss: list[Schema], iid: str) -> tuple[Schema, int]:
    """Return the schema after the oracle answers, and the number of questions."""
    opts: dict[str, list[Table | None]] = {}
    for s in ss:
        for t in s.tables:
            opts.setdefault(plain(t.name), [])
    for name, o in opts.items():
        for s in ss:
            t = next((t for t in s.tables if plain(t.name) == name), None)
            if t not in o:
                o.append(t)
    tabs = {n: o[0] for n, o in opts.items()}
    asked = 0
    for name, o in opts.items():
        if len(o) > 1:
            asked += 1
            tabs[name] = max(o, key=lambda t, n=name: value(build({**tabs, n: t}), iid))
    return build(tabs), asked


def main() -> list[str]:
    out: dict[str, dict[str, Schema | None]] = {"sample0": {}, "ask": {}, "oracle": {}}
    qs, tables = [], 0
    for i, c in contracts(RUN).items():
        ss = [s for s in [compile_contract(c) if c else None,
                          *(sample(i, k) for k in range(1, K))] if s]  # fmt: skip
        ok = [scores(s.model_dump(), i)[0] for s in ss]
        out["sample0"][i] = compile_contract(c) if c else None
        out["oracle"][i] = ss[ok.index(1.0)] if 1.0 in ok else out["sample0"][i]
        out["ask"][i], n = ask(ss, i) if ss else (None, 0)
        qs.append(n)
        tables += len(out["ask"][i].tables) if out["ask"][i] else 0
    return [f"Questions (disputed tables): {sum(qs)} over {len(qs)} items, mean "
            f"{sum(qs) / len(qs):.1f}, max {max(qs)}; items with no question: "
            f"{sum(q == 0 for q in qs)}; tables in the built schemas: {tables}.", "",
            *table(out)]  # fmt: skip


if __name__ == "__main__":
    text = "\n".join([f"# T65 oracle answers on disputed tables: {RUN}, tuning split (100 items)",
                      "", *main(), ""])  # fmt: skip
    Path(f"results/summaries/t65_ask_{RUN}.md").write_text(text)
    print(text)
