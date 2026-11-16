"""T68: designs that differ on purpose, and the best-of-set ceiling; tuning split only.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t68_diverse.py [N]
Each directed design is one contract call: the C5-GEPA prompt plus one design directive
(DIRECTIVES), temperature 0, own cache entry (the directive name is in the prompt version).
Sets of designs per item:
  samples   the 5 T62 samples of the plain prompt (sample 0 is the stored contract)
  directed  sample 0 and the 4 directed designs
  all       the 9 designs
Per design and per set: strict, no_nn, and the paper table F1, attribute F1, pk_tab and fk_tab
(bge-m3 matcher). A set row takes the best design per metric: the ceiling of any pick from
the set. "pairwise similarity" is the mean T62 similarity of two designs of a set (no gold).
N limits the run to the first N items (a smoke test; it writes no result file).
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

from t30_compile_contract import ITEMS
from t56_rschema_metric import bge
from t57_z3_value import S, scores
from t59_coverage import CLIENT
from t62_consensus import PROMPT, RUN, sim
from t67_select import GOLD, PAPER, designs

from t2s.compile import compile_contract
from t2s.errors import LLMError
from t2s.eval.rschema_metric import rschema_scores
from t2s.extract import contract_call
from t2s.llm import LLMResponse
from t2s.model import Schema

DIRECTIVES = {
    "surrogate": "Give every table one identifier column of its own as the primary key (for "
    "example order_id). Do not use a primary key of two or more columns.",
    "natural": "Do not add identifier columns that the text does not name. The primary key of "
    "a table is made of fields that the text names. A table that relates other tables has the "
    "combination of their keys as its primary key.",
    "few": "Use the fewest tables. Make a table only for a thing that the text describes with "
    "its own fields. Store a one-to-many relationship as a foreign key column, not as a table.",
    "many": "Make a separate table for each relationship and each event that the text names, "
    "with foreign keys to the things that it relates.",
}


class _Directed:
    """A client view that adds one design directive to the prompt and to its version."""

    def __init__(self, name: str) -> None:
        self.name = name

    def complete(self, prompt: str, prompt_version: str, purpose: str) -> LLMResponse:
        text = f"{prompt}\n\nDesign choice for this answer: {DIRECTIVES[self.name]}"
        return CLIENT.complete(text, f"{prompt_version}+{self.name}", purpose)


def directed(iid: str, name: str) -> Schema | None:
    try:
        c = contract_call(ITEMS[iid].description, _Directed(name), S.prompts_dir, PROMPT).value
    except LLMError:
        return None
    return compile_contract(c) if c and c.attributes else None


def main(limit: int | None) -> list[str]:
    base = dict(list(designs().items())[:limit])
    jobs = [(i, d) for i in base for d in DIRECTIVES]
    with ThreadPoolExecutor(8) as ex:
        new = dict(zip(jobs, ex.map(lambda p: directed(*p), jobs), strict=True))
    ss = {i: {**{f"sample {k}": s for k, s in enumerate(v)},
              **{d: new[i, d] for d in DIRECTIVES}} for i, v in base.items()}  # fmt: skip
    names = list(next(iter(ss.values())))
    up = bge({n: {i: v[n] for i, v in ss.items()} for n in names})
    gold: dict[str, dict[str, dict[str, float]]] = {}
    for i, v in ss.items():
        gold[i] = {}
        for n, s in v.items():
            a, p = scores(s.model_dump() if s else None, i), rschema_scores(
                s, ITEMS[i].gold_schema, up)  # fmt: skip
            gold[i][n] = {"strict": a[0], "no_nn": a[1], **{m: p[m] for m in PAPER}}
    lines = ["| design or set | " + " | ".join(GOLD) + " | no schema | pairwise similarity |",
             "|---|" + "---|" * (len(GOLD) + 2)]  # fmt: skip
    for n in ("sample 0", *DIRECTIVES):
        cells = [f"{sum(g[n][m] for g in gold.values()) / len(gold):.3f}" for m in GOLD]
        none = sum(v[n] is None for v in ss.values())
        lines.append(f"| {n} | " + " | ".join(cells) + f" | {none} | |")
    sets = {"samples (best of 5)": names[:5], "directed (best of 5)": [names[0], *DIRECTIVES],
            "all (best of 9)": names}  # fmt: skip
    for label, ns in sets.items():
        cells = [f"{sum(max(g[n][m] for n in ns) for g in gold.values()) / len(gold):.3f}"
                 for m in GOLD]  # fmt: skip
        pw = [sim(v[a], v[b]) for v in ss.values() for a, b in combinations(ns, 2)]
        lines.append(f"| {label} | " + " | ".join(cells) + f" | | {sum(pw) / len(pw):.3f} |")
    return lines


if __name__ == "__main__":
    limit = int(sys.argv[1]) if len(sys.argv) > 1 else None
    text = "\n".join([f"# T68 designs that differ on purpose: {RUN}, tuning split "
                      f"({limit or 100} items)", "", *main(limit), ""])  # fmt: skip
    if limit is None:
        Path(f"results/summaries/t68_diverse_{RUN}.md").write_text(text)
    print(text)
