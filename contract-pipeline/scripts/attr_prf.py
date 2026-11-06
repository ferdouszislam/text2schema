"""Attribute precision, recall, F1, and table accuracy (in the style of the RSchema paper).

Content table matching (align content=True). Table accuracy: the share of gold tables whose
columns are all matched and whose matched generated table has no extra column.
"""

from t2s.align import align
from t2s.eval.contract_score import Embed
from t2s.model import Schema


def attr_prf(gen: Schema, gold: Schema, embed: Embed | None) -> tuple[float, float, float, float]:
    al = align(gen, gold, embed, content=True)
    n_gen, n_gold, hit = len(gen.attributes()), len(gold.attributes()), len(al.pairs)
    p = hit / n_gen if n_gen else 0.0
    r = hit / n_gold if n_gold else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    t2g = {q.split(".")[0]: p_.split(".")[0] for p_, q in al.pairs}
    missing_t = {q.split(".")[0] for q in al.missing}
    extra_t = {e.split(".")[0] for e in al.extra}
    exact = sum(t.name in t2g and t.name not in missing_t and t2g[t.name] not in extra_t
                for t in gold.tables)  # fmt: skip
    return p, r, f, exact / len(gold.tables) if gold.tables else 0.0
