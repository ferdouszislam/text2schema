"""T79: pick one of nine designs with the examples that the model writes from the text; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t79_select.py VARIANT
The nine designs of an item are the stored C5-GEPA design, the T62 samples 1 to 4 and the 4
T68 directed designs (cached). Each design gets its own examples (T78: two model calls with
the text and the tables and columns of that design; "accept" examples get the rows that they
refer to). The score of a design is the share of its valid examples that it passes; a design
with no valid example scores 0. The pick is the design with the highest score; a tie goes to
the first design in the order above, so the stored design stays when no design is better.
The examples of two designs are not the same examples: the score compares each design with
what the model reads from the text in the words of that design.
The variants and the report are those of T72 (judged pass of the frozen rubric judge):
  examples   the pick
  examples4  the pick, then the steps of stack4 (links2, orphans, ref_ids)
Also printed: the items with a pick that is not the stored design, and the mean score of the
stored designs and of the picks.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
from t62_consensus import K, sample
from t68_diverse import DIRECTIVES, directed
from t78_examples import item

from t2s.compile import compile_contract
from t2s.model import Schema

VARIANTS = {"examples": (), "examples4": ("links2", "orphans", "ref_ids")}
NOTES: list[str] = []
BASE = loop.make


def score(iid: str, s: Schema) -> float:
    """Return the share of the valid examples of a design that the design passes."""
    oks = [ok for _, ok in item(iid, s) if ok is not None]
    return sum(oks) / len(oks) if oks else 0.0


def pick(iid: str, stored: Schema | None) -> tuple[Schema | None, float, float]:
    """Return the pick of one item, its score, and the score of the stored design."""
    more = [sample(iid, k) for k in range(1, K)] + [directed(iid, d) for d in DIRECTIVES]
    got = [(score(iid, s), s) for s in (stored, *more) if s and s.tables]
    if not got:
        return None, 0.0, 0.0
    best = max(got, key=lambda x: x[0])  # max keeps the first of equal scores
    return best[1], best[0], got[0][0] if stored and stored.tables else 0.0


def make(name: str) -> loop.Made:
    """Return the schema of each item: the pick, then the steps of the variant."""
    if name not in VARIANTS:
        return BASE(name)
    old = BASE("base")
    with ThreadPoolExecutor(8) as ex:
        res = dict(zip(old, ex.map(lambda i: pick(i, old[i]), old), strict=True))
    n = len(res)
    NOTES.append(f"Picks that are not the stored design: {sum(res[i][0] != old[i] for i in old)} "
                 f"of {n}. Mean score: stored {sum(r[2] for r in res.values()) / n:.3f}, pick "
                 f"{sum(r[1] for r in res.values()) / n:.3f}.")  # fmt: skip
    out: loop.Made = {}
    for i, (s, _, _) in res.items():
        c = s.as_contract() if s else None
        for step in VARIANTS[name]:
            c = loop.STEPS[step](i, c) if c else c
        out[i] = compile_contract(c) if c else None
    return out


loop.make = make

if __name__ == "__main__":
    name = sys.argv[1]
    lines = loop.main(name, None)
    text = "\n".join([f"# T79 design picked by examples, variant {name}: {loop.RUN}, "
                      f"{'held-out' if loop.HELD_OUT else 'tuning'} split", "",
                      *lines[:-2], NOTES[0], "", lines[-1]])  # fmt: skip
    Path(f"results/summaries/t79_select_{name}{loop.TAG}.md").write_text(text + "\n")
    print(text)
