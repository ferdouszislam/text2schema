"""T78: example databases written from the text, as tests of a design; 30 audited tuning items.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t78_examples.py
Two model calls for each item (prompts/examples.txt, the generator model; one call for
each kind, because the server stops an answer at 2048 tokens) get the text and the
tables and columns of the stored C5-GEPA design, without its rules. They write small databases
with a verdict: "accept" (the text allows the data) or "reject" (the text forbids it), each
with a quote. An example is valid when it parses and uses only the given tables and columns.
SQLite loads each valid example into the design: the design passes an "accept" example that it
stores and a "reject" example that it refuses. An "accept" example often leaves out a row that
another row refers to (11 of the 12 audited false alarms). So before the load, each "accept"
example gets those rows: for each foreign key of the design, a row with the referred values
and new values in the other columns. An "accept" example then cannot show a wrong foreign key.
The pack data/audit/t78_pack.md shows each example for a hand audit. The audit labels are in
data/audit/t78_labels.jsonl ({"unit": "item#n", "ok", "note"}: is the verdict of the example right
for the text? null is "not sure"). Five items have a label for each example; in the other
items only the examples that the design fails have a label. The report gives the right
examples of each kind in the five items, and for the failed examples how many are right (a
fault of the design) and how many are wrong (a false alarm), with the cause. The
report goes to results/summaries/t78_examples.md.
"""

import json
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import count
from pathlib import Path
from typing import Any

from t30_compile_contract import ITEMS
from t50_audit_pack import show
from t54_semantic import SPLITS, truth
from t58_conventions import contracts
from t72_loop import RUN

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.sqlite_check import accepts
from t2s.extract import parse_json
from t2s.llm import LLMClient, load_prompt
from t2s.model import Attribute, Inclusion, Instance, Key, Schema, Table

VERSION, TEMPLATE = load_prompt(Path("prompts/examples.txt"))
LABELS = Path("data/audit/t78_labels.jsonl")
KINDS = ("accept", "reject")
CLIENT = LLMClient(load_settings())
Example = dict[str, Any]


def ask(iid: str, s: Schema) -> list[Example]:
    """Return the examples that the model writes for one item; a failed call gives none."""
    tables = "\n".join(f"{t.name}: {', '.join(a.name for a in t.attributes)}" for t in s.tables)
    got: list[Example] = []
    for kind in KINDS:
        prompt = TEMPLATE.format(description=ITEMS[iid].description, tables=tables, kind=kind)
        try:
            more = parse_json(CLIENT.complete(prompt, VERSION, "examples").content)
        except (LLMError, LLMResponseError, ValueError):
            continue
        got += [
            e for e in more.get("examples", []) if isinstance(e, dict) and e.get("kind") == kind
        ]
    return got


def instance(e: Example, s: Schema) -> Instance | None:
    """Return the rows of an example as an instance; None when the example is not valid.

    Equal values get the same number. A missing column and null become NULL (-1).
    """
    cols = {t.name: [a.name for a in t.attributes] for t in s.tables}
    rows = e.get("rows")
    ids: dict[str, int] = {}
    if e.get("kind") not in KINDS or not isinstance(rows, dict) or not set(rows) <= set(cols):
        return None
    out: dict[str, list[dict[str, int]]] = {}
    for t, rs in rows.items():
        if not isinstance(rs, list) or not all(isinstance(r, dict) and set(r) <= set(cols[t])
                                               for r in rs):  # fmt: skip
            return None
        out[t] = [{c: -1 if r.get(c) is None else ids.setdefault(str(r[c]), len(ids))
                   for c in cols[t]} for r in rs]  # fmt: skip
    return Instance(rows=out) if any(out.values()) else None


def complete(inst: Instance, s: Schema) -> Instance:
    """Return the instance with a row added for each reference to a row that is not there.

    The added row has the referred values and a new value in each other column. A row added
    for a foreign key of a table to itself refers to itself. The passes stop after one for
    each table, so a cycle of foreign keys between tables stays open.
    """
    rows = {t: list(rs) for t, rs in inst.rows.items()}
    new = count(1 + max((v for rs in rows.values() for r in rs for v in r.values()), default=0))
    for _ in s.tables:
        for t in s.tables:
            for i in t.inclusions:
                have = [[p[a] for a in i.to_attrs] for p in rows.get(i.to_table, [])]
                cols = next(u for u in s.tables if u.name == i.to_table).attributes
                for r in list(rows.get(t.name, [])):  # a copy: the loop can add rows to it
                    want = [r[a] for a in i.from_attrs]
                    if -1 not in want and want not in have:
                        have.append(want)
                        row = {a.name: next(new) for a in cols}
                        if i.to_table == t.name:  # a new row of the same table refers to itself
                            row |= dict(zip(i.from_attrs, want, strict=True))
                        rows.setdefault(i.to_table, []).append(
                            row | dict(zip(i.to_attrs, want, strict=True))
                        )
    return Instance(rows=rows)


def item(iid: str, s: Schema, fill: bool = True) -> list[tuple[Example, bool | None]]:
    """Return each example of one item with: does the design pass it? None when not valid.

    With fill, an "accept" example gets the rows that its rows refer to (complete).
    """
    res: list[tuple[Example, bool | None]] = []
    for e in ask(iid, s):
        inst = instance(e, s)
        if inst and fill and e["kind"] == "accept":
            inst = complete(inst, s)
        res.append((e, None if inst is None else accepts(s, inst) == (e["kind"] == "accept")))
    return res


def pack(iid: str, s: Schema, res: list[tuple[Example, bool | None]]) -> list[str]:
    """Return the audit text of one item: the text, the design and each example."""
    lines = [f"## {iid}", "", ITEMS[iid].description.strip(), "", *show(s), ""]
    for n, (e, ok) in enumerate(res):
        state = {None: "not valid", True: "design passes", False: "DESIGN FAILS"}[ok]
        lines.append(f"[{n}] {e.get('kind')} ({state}): {e.get('why')} | quote: {e.get('quote')}")
        rows = e.get("rows")
        for t, rs in rows.items() if isinstance(rows, dict) else ():
            lines.append(f"    {t}: {json.dumps(rs, ensure_ascii=False)}")
    return [*lines, ""]


def report(all_res: dict[str, list[tuple[Example, bool | None]]]) -> list[str]:
    """Return the report lines: counts, the design result, and the audit result with labels."""
    flat = [(i, n, e, ok) for i, res in all_res.items() for n, (e, ok) in enumerate(res)]
    valid = [x for x in flat if x[3] is not None]
    lines = [f"Items {len(all_res)}, with examples {sum(bool(r) for r in all_res.values())}; "
             f"examples {len(flat)}, valid {len(valid)}.", ""]  # fmt: skip
    for k in KINDS:
        got = [x for x in valid if x[2]["kind"] == k]
        lines.append(f"- {k}: {len(got)} valid; the design passes {sum(bool(x[3]) for x in got)}, "
                     f"fails {sum(not x[3] for x in got)}.")  # fmt: skip
    raw = sum(ok is False for i in all_res for e, ok in item(i, MADE[i], False)
              if e["kind"] == "accept")  # fmt: skip
    lines.append(f"- Without the added rows the design fails {raw} accept examples.")
    if not LABELS.exists():
        return [*lines, "", "No audit labels."]
    recs = [json.loads(x) for x in LABELS.read_text().splitlines()]
    lab = {(u[0], int(u[2])): r for r in recs if (u := r["unit"].partition("#"))}
    full = [i for i, res in all_res.items() if all((i, n) in lab for n in range(len(res)))]
    lines += ["", f"Audit, the {len(full)} items with a label for each example:"]
    for k in KINDS:
        oks = [lab[x[0], x[1]]["ok"] for x in valid if x[0] in full and x[2]["kind"] == k]
        lines.append(f"- {k}: right {oks.count(True)} of {len(oks)}, wrong {oks.count(False)}, "
                     f"not sure {oks.count(None)}.")  # fmt: skip
    fails = [(x[2]["kind"], lab[x[0], x[1]]) for x in valid if not x[3] and (x[0], x[1]) in lab]
    lines += ["", f"Audit, the {len(fails)} examples that the design fails (all items):"]
    for k in KINDS:
        oks = [r["ok"] for kind, r in fails if kind == k]
        lines.append(
            f"- {k}: {oks.count(True)} right (a fault of the design), "
            f"{oks.count(False)} wrong (a false alarm), {oks.count(None)} not sure."
        )
    notes = Counter(r["note"] for _, r in fails if r["ok"] is False)
    return [*lines, "", "Wrong examples that the design fails, by cause:",
            *(f"- {c}: {n}" for c, n in notes.most_common())]  # fmt: skip


MADE = {i: compile_contract(c) for i in sorted(truth(SPLITS["dev"][0]))
        if (c := contracts(RUN)[i])}  # fmt: skip


def main() -> list[str]:
    made = MADE
    with ThreadPoolExecutor(8) as ex:
        all_res = dict(zip(made, ex.map(lambda i: item(i, made[i]), made), strict=True))
    text = [ln for i in made for ln in pack(i, made[i], all_res[i])]
    Path("data/audit/t78_pack.md").write_text("\n".join(text) + "\n")
    return report(all_res)


def _check() -> None:
    """Check complete on a table with a foreign key to itself (it must stop and be accepted)."""
    a = [Attribute(table="e", name=n, dtype="int") for n in ("id", "boss")]
    s = Schema(tables=[Table(name="e", attributes=a, not_nulls=[],
                             keys=[Key(table="e", attrs=["id"], primary=True)],
                             inclusions=[Inclusion(from_table="e", from_attrs=["boss"],
                                                   to_table="e", to_attrs=["id"])])])  # fmt: skip
    one = Instance(rows={"e": [{"id": 1, "boss": 2}]})
    assert not accepts(s, one) and accepts(s, complete(one, s))


if __name__ == "__main__":
    _check()
    out = "\n".join([f"# T78: examples as tests, {RUN}, 30 audited tuning items", "", *main()])
    Path("results/summaries/t78_examples.md").write_text(out + "\n")
    print(out)
