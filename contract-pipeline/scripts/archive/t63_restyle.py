"""T63: restyle C5-GEPA contracts to the style of gold examples (restyle-v1), tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t63_restyle.py [RUN]
One LLM call per item: the stored contract, and the gold contracts of the 3 most similar
other tuning items (bge-m3 cosine of the descriptions, leave one out) as style examples.
The call may change tables, keys, ID columns and foreign keys; it must keep the data fields.
Variants:
  none      the stored contracts
  restyle   every restyled contract (the stored one when the call fails)
  guarded   the restyled contract only when it keeps the content: the names of the columns
            that are in no key and no foreign key are the same set as before; else the stored
            contract. This is a name check, not a proof.
Metrics as in T58. RUN defaults to final-c5-gepa.
"""

import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t35_fewshot as fs
from t30_compile_contract import EMBED
from t58_conventions import contracts
from t59_coverage import CLIENT, table

from t2s.compile import compile_contract
from t2s.errors import LLMError, LLMResponseError
from t2s.eval.rschema_metric import plain
from t2s.extract import parse_contract_response
from t2s.llm import load_prompt
from t2s.model import Contract, Schema

VERSION, TEMPLATE = load_prompt(Path("prompts/restyle.txt"))
fs.K = 3


def restyle(n: int, c: Contract, vecs: list[list[float]]) -> Contract | None:
    """Return the restyled contract of tuning item number n; None on a failed call."""
    ex = "\n\n----\n\n".join(fs.example(j) for j in fs.neighbours(vecs, n))
    prompt = TEMPLATE.format(description=fs.ITEMS[n].description, examples=ex,
                             contract=json.dumps(c.model_dump(exclude={"source"})))  # fmt: skip
    try:
        new = parse_contract_response(CLIENT.complete(prompt, VERSION, "restyle").content)[0]
    except (LLMError, LLMResponseError):
        return None
    return new if new.attributes else None


def data(c: Contract) -> set[str]:
    """Return the plain names of the columns that are in no key and no foreign key."""
    used = {(k.table, a) for k in c.keys for a in k.attrs}
    used |= {(i.from_table, a) for i in c.inclusions for a in i.from_attrs}
    return {plain(a.name) for a in c.attributes if (a.table, a.name) not in used}


def main(run: str) -> list[str]:
    ks = contracts(run)
    texts = [it.description for it in fs.ITEMS]
    vecs = [v for k in range(0, len(texts), 32) for v in EMBED(texts[k : k + 32])]
    jobs = [(n, ks[it.item_id]) for n, it in enumerate(fs.ITEMS)]
    with ThreadPoolExecutor(8) as ex:
        new = list(ex.map(lambda j: restyle(j[0], j[1], vecs) if j[1] else None, jobs))
    out: dict[str, dict[str, Schema | None]] = {"none": {}, "restyle": {}, "guarded": {}}
    failed = changed = kept = 0
    for (n, c), r in zip(jobs, new, strict=True):
        i = fs.ITEMS[n].item_id
        old = compile_contract(c) if c else None
        got = compile_contract(r) if r else None
        ok = bool(c and r and data(c) == data(r))
        failed, changed, kept = failed + (c is not None and r is None), \
            changed + (got is not None and got != old), kept + ok  # fmt: skip
        out["none"][i], out["restyle"][i], out["guarded"][i] = old, got or old, got if ok else old
    return [f"Items: {len(jobs)}; failed calls: {failed}; schema changed: {changed}; "
            f"content kept (name check): {kept}.", "", *table(out)]  # fmt: skip


if __name__ == "__main__":
    run = sys.argv[1] if len(sys.argv) > 1 else "final-c5-gepa"
    text = "\n".join([f"# T63 restyle to gold style ({VERSION}): {run}, tuning split (100 items)",
                      "", *main(run), ""])  # fmt: skip
    Path(f"results/summaries/t63_restyle_{run}.md").write_text(text)
    print(text)
