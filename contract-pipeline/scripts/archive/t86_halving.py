"""T86: elicitation by halving, with the exact implication checker (T85) as the judge of rules.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/archive/t86_halving.py [test]
"test" runs the held-out split (run once); files then end in _test.
An upper bound, not a method: as in T83, the answers come from the gold schema.
The nine designs and their Z3 classes are those of T81; one design stands for each class, and
the class of the stored design comes first (it is the anchor). Each class design is put in the
names of the anchor (T34 alignment); rules on columns that the anchor does not have are left
out. The exact checker (keys, FDs, unary inclusions, finite databases, no nulls) then decides,
for each rule that some class has, which live classes imply it. A question is a rule that
splits the live classes; the question asked is the one whose split is most even (version-space
halving, as in oracle-guided synthesis: Jha et al., ICSE 2010). The simulated user answers it
as in T83 (does the gold schema, in the anchor names, imply the rule?); a rule that gold
cannot answer is dropped without a question. The classes that disagree with the answer leave.
This stops when one class is left or no rule splits the live classes. The pick after q
questions is the first live class. Every pick agrees with every answer by proof (exact
implication), not only on databases of 3 rows. A design outside the exact fragment (an
inclusion over two or more columns) keeps the stored design.
The report gives the judged pass of the pick for q = 0 to 5 and with no limit, as in T83.
"""

import sys
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import EMBED, mcnemar
from t62_consensus import K, sample
from t68_diverse import DIRECTIVES, directed
from t81_agree import classes
from t83_oracle import QS, needed
from t85_exact import no_nulls

from t2s.align import align, project_with_drops
from t2s.model import Contract, NotNull, Schema
from t2s.verify.exact import OutsideFragment, Theory

STATS: Counter[str] = Counter()


def projected(anchor: Schema, reps: list[Schema]) -> list[Contract]:
    """Return each class design in the names of the anchor, with no nulls."""
    out = []
    for s in reps:
        spec, _ = project_with_drops(s.as_contract(), align(anchor, s, EMBED, content=True), anchor)
        out.append(no_nulls(spec, anchor.attributes()))
    return out


def elicit(iid: str, anchor: Schema, reps: list[Schema]) -> list[int]:
    """Return the live class after each answered question (index 0: before any question)."""
    cs = projected(anchor, reps)
    ths = [Theory(c) for c in cs]
    pool = {repr(r): r for c in cs for r in c.constraints() if not isinstance(r, NotNull)}
    live, after = list(range(len(reps))), [0]
    while len(live) > 1:
        votes = {k: [ths[c].implies(r) for c in live] for k, r in pool.items()}
        split = sorted((k for k, v in votes.items() if any(v) and not all(v)),
                       key=lambda k: -min(sum(votes[k]), len(live) - sum(votes[k])))  # fmt: skip
        ans = None
        for k in split:
            ans = needed(iid, anchor, pool.pop(k))
            STATS[str(ans)] += 1
            if ans is not None:
                live = [c for c, v in zip(live, votes[k], strict=True) if v == ans]
                after.append(live[0])
                break
        if ans is None:
            STATS["no split"] += len(live) > 1
            break
    return after


def picks(iid: str, stored: Schema | None) -> list[float]:
    """Return the judged pass of stored and of the pick after q questions for each q in QS."""
    ss = [stored] + [sample(iid, k) for k in range(1, K)] + [directed(iid, d) for d in DIRECTIVES]
    ss = [s if s and s.tables else None for s in ss]
    cls = classes(ss)
    reps = [cls.index(c) for c in sorted({c for c in cls if c >= 0})]
    if cls[0] >= 0:
        reps.remove(0)
        reps.insert(0, 0)
    try:
        after = elicit(iid, ss[reps[0]], [ss[r] for r in reps]) if len(reps) > 1 else [0]  # type: ignore[arg-type,misc]
    except OutsideFragment:
        STATS["outside"] += 1
        after = [0]
    got = [reps[after[min(q, len(after) - 1)]] if reps else 0 for q in QS]
    judged = {n: loop.verdict(iid, ss[n])["judged"] for n in {0, *got}}
    return [judged[n] for n in (0, *got)]


def main() -> list[str]:
    made = loop.make("base")
    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(lambda i: picks(i, made[i]), made))
    n = len(res)
    lines = ["| questions at most | judged pass | lost / gained against stored | p |",
             "|---|---|---|---|"]  # fmt: skip
    for q in range(len(QS)):
        lost = sum(r[0] > r[q + 1] for r in res)
        won = sum(r[q + 1] > r[0] for r in res)
        lines.append(f"| {QS[q] if QS[q] < 99 else 'no limit'} | "
                     f"{sum(r[q + 1] for r in res) / n:.3f} | {lost} / {won} | "
                     f"{mcnemar(lost, won):.4f} |")  # fmt: skip
    return [*lines, "", f"Items {n}; stored {sum(r[0] for r in res) / n:.3f}. Questions "
            f"answered: {STATS['True'] + STATS['False']} (gold needs the rule: {STATS['True']}, "
            f"not: {STATS['False']}); rules with no answer: {STATS['None']}; items that stop "
            f"with classes no rule splits: {STATS['no split']}; items outside the exact "
            f"fragment: {STATS['outside']}."]  # fmt: skip


if __name__ == "__main__":
    loop.HELD_OUT = sys.argv[1:] == ["test"]
    tag = "_test" if loop.HELD_OUT else ""
    split = "held-out" if loop.HELD_OUT else "tuning"
    text = "\n".join([f"# T86 halving elicitation with exact implication: {loop.RUN}, {split} "
                      "split", "", *main()])  # fmt: skip
    Path(f"results/summaries/t86_halving{tag}.md").write_text(text + "\n")
    print(text)
