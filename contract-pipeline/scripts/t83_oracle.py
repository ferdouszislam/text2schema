"""T83: a simulated user answers questions on the Z3 instances between designs.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t83_oracle.py [test]
"test" runs the held-out split (run once); files then end in _test.
An upper bound, not a method: the answers come from the gold schema. It measures what one
answer from outside the model is worth when the solver chooses the question.
The nine designs and their Z3 classes are made as in T81 (cached on the tuning split); the
frozen rubric judge (T72) judges each pick. One design stands for each class; the
class of the stored design comes first. Each round takes the first two classes x and y. The
two-sided Z3 check of x against y (as in T74: matched columns, k = 3, NOT NULL rules left out)
gives the rules that only one of the two has, each with a small database that tells them apart.
The simulated user answers the first of these rules that it can answer: does the gold schema
need the rule? The gold rules are put in the names of x (the alignment of T51, as in the judge
units), and Z3 checks if they imply the rule. A rule on a column that gold does not have gets
no answer. The design that disagrees with the answer leaves; with no answerable rule, y leaves
without a question. The pick after q questions is the first class left. The report gives the
judged pass of the pick for q = 0 to 5 and with no limit.
"""

import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import EMBED, ITEMS, mcnemar
from t62_consensus import K, sample
from t68_diverse import DIRECTIVES, directed
from t81_agree import classes
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.align import align, project_with_drops, restrict
from t2s.gold import gold_contract
from t2s.model import Constraint, Inclusion, Key, Schema, constraint_refs
from t2s.verify.check import check_contracts

QS = (0, 1, 2, 3, 5, 99)
STATS: Counter[str] = Counter()


def needed(iid: str, x: Schema, r: Constraint) -> bool | None:
    """Return True when gold implies rule r of the names of x; None when gold cannot say."""
    al = align(x, ITEMS[iid].gold_schema, EMBED, content=True, v2=True)
    spec, _ = project_with_drops(gold_contract(ITEMS[iid].gold_schema), al, x)
    known = {a.qname for a in spec.attributes}
    if not set(constraint_refs(r)) <= known:
        return None
    one = spec.model_copy(update={"keys": [r] if isinstance(r, Key) else [], "fds": [],
                                  "inclusions": [r] if isinstance(r, Inclusion) else [],
                                  "not_nulls": []})  # fmt: skip
    return not any(v.direction == "too_weak" for v in check_contracts(spec, one, 3, 10).violations)


def loser(iid: str, x: Schema, y: Schema) -> int | None:
    """Return 0 when x leaves, 1 when y leaves, None when no rule between them has an answer."""
    al = align(x, y, EMBED, content=True)
    spec, _ = project_with_drops(y.as_contract(), al, x)
    impl, _ = restrict(x.as_contract(), {p for p, _ in al.pairs})
    for v in check_contracts(impl, spec, 3, 10).violations:
        r = v.constraint
        if not isinstance(r, Key | Inclusion):
            continue
        ans = needed(iid, x, r)
        STATS[str(ans)] += 1
        if ans is not None:
            y_has = v.direction == "too_weak"  # the database meets x and breaks this rule of y
            return int(ans != y_has)  # y has the rule and gold needs it: x leaves (0)
    return None


def picks(iid: str, stored: Schema | None) -> tuple[list[int], list[float]]:
    """Return the index of the pick after q questions for each q in QS, and the judged pass."""
    ss = [stored] + [sample(iid, k) for k in range(1, K)] + [directed(iid, d) for d in DIRECTIVES]
    ss = [s if s and s.tables else None for s in ss]
    cls = classes(ss)
    live = [cls.index(c) for c in sorted({c for c in cls if c >= 0})]
    if cls[0] >= 0:
        live.remove(0)
        live.insert(0, 0)
    after = [live[0]] if live else [0]
    while len(live) > 1:
        x, y = live[0], live[1]
        out = loser(iid, ss[x], ss[y])  # type: ignore[arg-type]
        live.pop(1 if out in (1, None) else 0)
        if out is not None:
            after.append(live[0])
    got = [after[min(q, len(after) - 1)] for q in QS]
    judged = {n: loop.verdict(iid, ss[n])["judged"] for n in {0, *got}}
    return got, [judged[n] for n in (0, *got)]


def main() -> list[str]:
    made = loop.make("base")
    with ThreadPoolExecutor(8) as ex:
        res = list(tqdm(ex.map(lambda i: picks(i, made[i])[1], made), total=len(made),
                        desc="picks"))  # fmt: skip
    n = len(res)
    lines = ["| questions at most | judged pass | lost / gained against stored | p |",
             "|---|---|---|---|"]  # fmt: skip
    for q in range(len(QS)):
        lost = sum(r[0] > r[q + 1] for r in res)
        won = sum(r[q + 1] > r[0] for r in res)
        lines.append(f"| {QS[q] if QS[q] < 99 else 'no limit'} | "
                     f"{sum(r[q + 1] for r in res) / n:.3f} | {lost} / {won} | "
                     f"{mcnemar(lost, won):.4f} |")  # fmt: skip
    asked = sum(STATS[k] for k in ("True", "False"))
    return [*lines, "", f"Items {n}; stored {sum(r[0] for r in res) / n:.3f}. Questions "
            f"answered: {asked} (gold needs the rule: {STATS['True']}, not: {STATS['False']}); "
            f"rules with no answer: {STATS['None']}."]  # fmt: skip


if __name__ == "__main__":
    loop.HELD_OUT = sys.argv[1:] == ["test"]
    tag = "_test" if loop.HELD_OUT else ""
    split = "held-out" if loop.HELD_OUT else "tuning"
    text = "\n".join([f"# T83 simulated user (gold) on Z3 instances: {loop.RUN}, {split} split",
                      "", *main()])  # fmt: skip
    Path(f"results/summaries/t83_oracle{tag}.md").write_text(text + "\n")
    print(text)
