"""T61: do independent runs agree with each other more than with gold? (benchmark ceiling)

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t61_agreement.py \
       TAG RUN [RUN ...]
Each run is scored as the prediction against gold, and against the final schema of every
other run as the reference ("vs runs" is the mean over the other runs). Metrics: strict
(gold_pass_full, content table matching, with the reference in the place of gold) and the
paper table, attribute, PK and FK accuracy with the bge-m3 matcher (upper bound). An item
with no schema on either side scores 0. No LLM calls. TAG names the output file. The runs
of "configs" share one generator model, so their agreement is an upper bound of the agreement
of independent designers; "models" has one configuration (C2-F2) with three generator models.
"""

import sys
from pathlib import Path

from t30_compile_contract import EMBED, ITEMS
from t56_rschema_metric import S, bge, schemas

from t2s.align import align
from t2s.eval.metrics import contract_metrics
from t2s.eval.rschema_metric import Names, rschema_scores
from t2s.model import Schema
from t2s.run import tune_ids

COLS = ("strict", "table_acc", "attr_acc", "pk_acc", "fk_acc")


def score(pred: Schema | None, ref: Schema | None, n: Names) -> list[float]:
    if pred is None or ref is None:
        return [0.0] * len(COLS)
    m = contract_metrics(pred, ref, align(pred, ref, EMBED, content=True), 3, 10)
    p = rschema_scores(pred, ref, n)
    return [float(m["gold_pass_full"]), *(p[c] for c in COLS[1:])]


def main(runs: dict[str, dict[str, Schema | None]]) -> list[str]:
    n, tune = bge(runs), set(tune_ids(list(ITEMS), S.split_size, S.split_seed))
    gold: dict[str, Schema | None] = {i: x.gold_schema for i, x in ITEMS.items()}
    cell = {(a, b): {i: score(runs[a][i], ref[i], n) for i in ITEMS}
            for a in runs for b, ref in (("gold", gold), *runs.items()) if a != b}  # fmt: skip
    out = ["| split | prediction | reference | " + " | ".join(COLS) + " |",
           "|---|---|---|" + "---|" * len(COLS)]  # fmt: skip
    for split, keep in (("tuning", tune), ("held-out", set(ITEMS) - tune)):
        for a in runs:
            for name, refs in (("gold", ["gold"]), ("other runs", [b for b in runs if b != a])):
                mean = [sum(cell[a, b][i][k] for b in refs for i in keep) / (len(refs) * len(keep))
                        for k in range(len(COLS))]  # fmt: skip
                out.append(f"| {split} | {a} | {name} | " +
                           " | ".join(f"{100 * v:.1f}" for v in mean) + " |")  # fmt: skip
    return out


if __name__ == "__main__":
    text = "\n".join([f"# T61 agreement of runs with gold and with each other ({sys.argv[1]})",
                      "", *main({r: schemas(r) for r in sys.argv[2:]}), ""])  # fmt: skip
    Path(f"results/summaries/t61_agreement_{sys.argv[1]}.md").write_text(text)
    print(text)
