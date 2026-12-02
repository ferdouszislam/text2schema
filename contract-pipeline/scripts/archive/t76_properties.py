"""T76: checklist entries as solver properties, proved or refuted with a database; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t76_properties.py
The checklist and the locations are those of T69 (gpt-oss-120b, medium; cached). T69 does not
check the stated numbers. Here Z3 decides each "one", "many" and "key" entry on the stored
schema, with 2 rows per table and all the rules of the schema:
  link rows  the rows that store which T goes with which U: the table of T when it has a
             foreign key to the table of U (T side: its primary key; U side: the foreign key
             columns), the table of U in the other direction, or a third table with a foreign
             key to each. With none of these the entry is "no link" (T69 reports that).
  one        proved when no accepted database has two link rows with the same T and two U
  many       proved when an accepted database has two link rows with the same T and two U,
             and one with the same U and two T; with "repeat", also two rows for the same pair
  key        proved when no accepted database has two rows of the table with the same fields
An entry that is not proved is refuted: Z3 has a database that shows it, or shows that none
exists. Reported: the entries by kind and result, and on the 30 audited items (T50) how
"an entry is refuted" and T69 with it agree with the audit verdict.
"""

import threading
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import z3
from t54_semantic import SPLITS, kappa, truth
from t58_conventions import contracts
from t69_requirements import checklist, locate
from t72_loop import RUN

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.eval.requirements import Req, Where, _Index, check
from t2s.llm import LLMClient
from t2s.model import Schema, Table
from t2s.verify.encode import NULL, encode, make_cells

CLIENT = LLMClient(load_settings(judge_model="gpt-oss-120b", judge_reasoning="medium",
                                 max_tokens=16384))  # fmt: skip
Z3 = threading.Lock()
Link = tuple[Table, list[str], list[str]]


def link(s: Schema, a: Table, b: Table) -> Link | None:
    """Return the table and the columns of the link rows of a (T side) and b (U side)."""
    pk = {t.name: next((k.attrs for k in t.keys if k.primary), None) for t in s.tables}
    for i in a.inclusions:
        if i.to_table == b.name and pk[a.name] and a is not b:
            return a, pk[a.name], i.from_attrs
    for i in b.inclusions:
        if i.to_table == a.name and pk[b.name] and a is not b:
            return b, i.from_attrs, pk[b.name]
    for t in s.tables:
        fa = next((i.from_attrs for i in t.inclusions if i.to_table == a.name), None)
        fb = next((i.from_attrs for i in t.inclusions if i.to_table == b.name
                   and i.from_attrs != fa), None)  # fmt: skip
        if fa and fb and t is not a and t is not b:
            return t, fa, fb
    return None


def can(s: Schema, t: Table, same: list[str], differ: list[str]) -> bool:
    """Return True when the schema accepts two rows of t equal on same and not on differ."""
    with Z3:
        ctx = z3.Context()
        cells = make_cells(s.attributes(), 2, ctx)
        solver = z3.Solver(ctx=ctx)
        solver.set("timeout", 10000)
        col = lambda a: cells[f"{t.name}.{a}"]  # noqa: E731
        solver.add(encode(s.as_contract(), 2, cells, ctx).formula())
        solver.add(*[col(a)[0] == col(a)[1] for a in same])
        solver.add(*[v != NULL for a in [*same, *differ] for v in col(a)])
        if differ:
            solver.add(z3.Or(*[col(a)[0] != col(a)[1] for a in differ], ctx))
        return bool(solver.check() == z3.sat)


def decide(r: Req, w: Where, s: Schema, home: dict[str, Table]) -> str:
    """Return proved, refuted or no link for one entry; an empty string for the other kinds."""
    if r["kind"] == "key":
        got = _Index(s).cols(w.get("at", []))
        return "" if got is None else "refuted" if can(s, got[0], sorted(got[1]), []) else "proved"
    a, b = home.get(str(r.get("thing")).lower()), home.get(str(r.get("to")).lower())
    if r["kind"] not in ("one", "many") or a is None or b is None:
        return ""
    ln = link(s, a, b)
    if ln is None:
        return "no link"
    t, ca, cb = ln
    if r["kind"] == "one":
        return "refuted" if can(s, t, ca, cb) else "proved"
    ok = can(s, t, ca, cb) and can(s, t, cb, ca) and (not r.get("repeat") or can(s, t, ca + cb, []))
    return "proved" if ok else "refuted"


def item(iid: str, s: Schema) -> tuple[list[tuple[str, str]], bool] | None:
    """Return (kind, result) of each decided entry and the T69 verdict; None on no answer."""
    reqs = checklist(CLIENT, iid)
    where = locate(CLIENT, iid, s, reqs) if reqs else None
    if reqs is None or where is None:
        return None
    ix, home = _Index(s), {}
    for r, w in zip(reqs, where, strict=True):
        at = w.get("at", [])
        if r["kind"] == "thing" and at and "." not in at[0] and (t := ix.table(at[0])):
            home[str(r["thing"]).lower()] = t
    got = [(r["kind"], decide(r, w, s, home)) for r, w in zip(reqs, where, strict=True)]
    return [x for x in got if x[1]], not any(check(reqs, where, s))


def main() -> list[str]:
    todo = {i: compile_contract(c) for i, c in contracts(RUN).items() if c and c.attributes}
    with ThreadPoolExecutor(8) as ex:
        res = dict(zip(todo, ex.map(lambda i: item(i, todo[i]), todo), strict=True))
    got = {i: r for i, r in res.items() if r is not None}
    c = Counter(x for r in got.values() for x in r[0])
    lines = ["| kind | proved | refuted | no link |", "|---|---|---|---|"]
    lines += [f"| {k} | {c[k, 'proved']} | {c[k, 'refuted']} | {c[k, 'no link']} |"
              for k in ("one", "many", "key")]  # fmt: skip
    want = truth(SPLITS["dev"][0])
    lines += ["", f"Items with an answer: {len(got)} of {len(todo)}; items with a refuted entry: "
              f"{sum(any(x[1] == 'refuted' for x in r[0]) for r in got.values())}.", "",
              "| verdict on the 30 audited items | says correct | accuracy | kappa |",
              "|---|---|---|---|"]  # fmt: skip
    clean = {i: not any(x[1] == "refuted" for x in r[0]) for i, r in got.items()}
    both = {i: got[i][1] and clean[i] for i in got}
    for name, ok in (("T69 entry check (no key-limit question)", {i: r[1] for i, r in got.items()}),
                     ("no refuted entry", clean),
                     ("T69 entry check and no refuted entry", both)):  # fmt: skip
        pairs = [(want[i], ok[i]) for i in want if i in ok]
        lines.append(
            f"| {name} | {sum(b for _, b in pairs)} of {len(pairs)} | "
            f"{sum(a == b for a, b in pairs) / len(pairs):.2f} | {kappa(pairs):.2f} |"
        )
    return lines


if __name__ == "__main__":
    text = "\n".join([f"# T76 checklist entries as solver properties: {RUN}, tuning split", "",
                      *main(), ""])  # fmt: skip
    Path("results/summaries/t76_properties.md").write_text(text)
    print(text)
