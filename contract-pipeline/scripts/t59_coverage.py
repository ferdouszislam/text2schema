"""T59: coverage repair of C5-GEPA contracts (prompts/coverage.txt), tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t59_coverage.py [RUN]
One LLM call per item lists fields that the text names but the contract does not store. A
field is added to an existing table; with "references" to a table that has a one-column
primary key, it also gets a foreign key to that table. Variants:
  none      the stored contracts
  raw       every listed field whose table exists and whose name is new in that table
  guarded   raw, and the field name words occur in one sentence of the text (5-letter prefixes)
Metrics as in T58: strict, no_nn, paper accuracy (bge-m3 upper / substring lower), and
McNemar on strict against none. RUN defaults to final-c5-gepa.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from t30_compile_contract import ITEMS, mcnemar
from t56_rschema_metric import bge
from t57_z3_value import NONE, scores
from t58_conventions import PAPER, _paper, contracts

from t2s.compile import compile_contract
from t2s.config import load_settings
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.rschema_metric import plain
from t2s.eval.semantic import sentences, supported, words
from t2s.extract import parse_json
from t2s.llm import LLMClient, load_prompt
from t2s.model import Attribute, Contract, Inclusion, Schema

VERSION, TEMPLATE = load_prompt(Path("prompts/coverage.txt"))
CLIENT = LLMClient(load_settings())
DTYPES = {"int", "text", "real", "date", "bool"}


def ask(iid: str, c: Contract) -> list[dict]:  # type: ignore[type-arg]
    """Return the fields the model lists as missing; [] on a failed call."""
    tables = {}
    for a in c.attributes:
        tables.setdefault(a.table, []).append(a.name)
    shown = "\n".join(f"{t}: {', '.join(v)}" for t, v in tables.items())
    prompt = TEMPLATE.format(description=ITEMS[iid].description, tables=shown)
    try:
        got = parse_json(CLIENT.complete(prompt, VERSION, "coverage").content).get("missing", [])
    except (LLMError, LLMResponseError, ValueError):
        return []
    return [m for m in got if isinstance(m, dict)]


def add(iid: str, c: Contract, fields: list[dict], guard: bool) -> tuple[Contract, int]:  # type: ignore[type-arg]
    """Return the contract with the accepted fields added, and how many were added."""
    sents, n = sentences(ITEMS[iid].description), 0
    attrs, incs = list(c.attributes), list(c.inclusions)
    pks = {k.table: k.attrs for k in c.keys if k.primary and len(k.attrs) == 1}
    for m in fields:
        t, name = str(m.get("table", "")), str(m.get("name", ""))
        have = {plain(a.name) for a in attrs if a.table == t}
        if not name or not have or plain(name) in have:
            continue
        if guard and not (words(name) and supported([words(name)], sents)):
            continue
        ref = m.get("references")
        dtype = m.get("dtype") if m.get("dtype") in DTYPES else "text"
        if ref in pks:
            dtype = next(a.dtype for a in attrs if a.table == ref and a.name == pks[ref][0])
            incs.append(Inclusion(from_table=t, from_attrs=[name], to_table=ref, to_attrs=pks[ref]))
        attrs.append(Attribute(table=t, name=name, dtype=dtype))
        n += 1
    return c.model_copy(update={"attributes": attrs, "inclusions": incs}), n


def main(run: str) -> list[str]:
    ks = {i: k for i, k in contracts(run).items()}
    with ThreadPoolExecutor(8) as ex:
        asked = dict(zip(ks, ex.map(lambda i: ask(i, ks[i]) if ks[i] else [], ks), strict=True))
    out: dict[str, dict[str, Schema | None]] = {"none": {}, "raw": {}, "guarded": {}}
    added = {"raw": 0, "guarded": 0}
    for i, k in ks.items():
        out["none"][i] = compile_contract(k) if k else None
        for v in ("raw", "guarded"):
            new, n = add(i, k, asked[i], v == "guarded") if k else (None, 0)
            out[v][i], added[v] = (compile_contract(new) if new else None), added[v] + n
    return [f"Fields listed by the model: {sum(len(v) for v in asked.values())}; added: "
            f"raw {added['raw']}, guarded {added['guarded']}.", "", *table(out)]  # fmt: skip


def table(out: dict[str, dict[str, Schema | None]]) -> list[str]:
    up = bge(out)
    lines = ["| variant | strict | no_nn | " + " | ".join(f"{m} (up / low)" for m in PAPER)
             + " | strict vs none (lost / gained, p) |", "|---|---|---|" + "---|" * 5]  # fmt: skip
    base: dict[str, float] = {}
    for v, got in out.items():
        st = {i: scores(s.model_dump() if s else None, i) for i, s in got.items()}
        base = base or {i: x[0] for i, x in st.items()}
        b = sum(base[i] > x[0] for i, x in st.items())
        c = sum(x[0] > base[i] for i, x in st.items())
        pa = [_paper(got, n) for n in (up, NONE)]
        cells = [f"{100 * pa[0][m]:.1f} / {100 * pa[1][m]:.1f}" for m in PAPER]
        mean = [sum(x[k] for x in st.values()) / len(st) for k in (0, 1)]
        lines.append(f"| {v} | {mean[0]:.3f} | {mean[1]:.3f} | " + " | ".join(cells)
                     + f" | {b} / {c}, p = {mcnemar(b, c):.4f} |")  # fmt: skip
    return lines


if __name__ == "__main__":
    run = sys.argv[1] if len(sys.argv) > 1 else "final-c5-gepa"
    text = "\n".join([f"# T59 coverage repair ({VERSION}): {run}, tuning split (100 items)", "",
                      *main(run), ""])  # fmt: skip
    Path(f"results/summaries/t59_coverage_{run}.md").write_text(text)
    print(text)
