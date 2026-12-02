"""T82: pick one of nine designs by questions on the Z3 instances that tell them apart; tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t82_ask.py
The nine designs and their Z3 classes are those of T81. One design stands for each class (the
first design of the class). For each pair of these designs, the two-sided Z3 check (T74, k = 3,
on the matched columns, NOT NULL rules left out) gives one small database per rule that only
one design has: one design accepts it and the other rejects it. The judge of T74
(gpt-oss-120b, medium, prompts/judge_v2.txt) reads the text and the database and answers
ALLOWED or FORBIDDEN, for at most LIMIT databases of each pair. ALLOWED gives a point to the
design that accepts the database, FORBIDDEN to the design that rejects it. The score of a
design is its points divided by its questions. The pick is the design with the highest score;
a tie goes to the class of the stored design, then to the first class. An item with one class
keeps the stored design (no question).
T74 used the same questions to change single rules of the stored design; here they select a
whole design, because a right design is among the nine in 92 of 100 items (T81).
The report is that of T72 (judged pass of the frozen rubric judge), with the variant "ask".
"""

from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import EMBED
from t62_consensus import K, sample
from t68_diverse import DIRECTIVES, directed
from t74_disputes import answer
from t81_agree import classes

from t2s.align import align, project_with_drops, restrict
from t2s.model import NotNull, Schema
from t2s.verify.check import check_contracts

LIMIT = 4
STATS: Counter[str] = Counter()
BASE = loop.make


def duel(iid: str, a: Schema, b: Schema) -> tuple[int, int]:
    """Return the points of a and of b from the questions on the databases that tell them apart."""
    al = align(a, b, EMBED, content=True)
    spec, _ = project_with_drops(b.as_contract(), al, a)
    impl, _ = restrict(a.as_contract(), {p for p, _ in al.pairs})
    got = [v for v in check_contracts(impl, spec, 3, 10).violations
           if not isinstance(v.constraint, NotNull)][:LIMIT]  # fmt: skip
    pa = pb = 0
    for v in got:
        said = answer(iid, v)
        STATS[str(said)] += 1
        a_accepts = v.direction == "too_weak"  # the database meets a and breaks a rule of b
        if said in ("ALLOWED", "FORBIDDEN"):
            if (said == "ALLOWED") == a_accepts:
                pa += 1
            else:
                pb += 1
    return pa, pb


def pick(iid: str, stored: Schema | None) -> Schema | None:
    """Return the design with the best score in the questions between the classes."""
    ss = [stored] + [sample(iid, k) for k in range(1, K)] + [directed(iid, d) for d in DIRECTIVES]
    ss = [s if s and s.tables else None for s in ss]
    cls = classes(ss)
    reps = [cls.index(c) for c in sorted({c for c in cls if c >= 0})]
    if len(reps) < 2:
        return stored if stored and stored.tables else next((s for s in ss if s), None)
    pts, asked = Counter[int](), Counter[int]()
    for x, y in combinations(reps, 2):
        px, py = duel(iid, ss[x], ss[y])  # type: ignore[arg-type]
        pts[x], pts[y] = pts[x] + px, pts[y] + py
        asked[x] += px + py
        asked[y] += px + py
    score = {r: pts[r] / asked[r] if asked[r] else 0.0 for r in reps}
    first = reps[cls[0]] if cls[0] >= 0 else reps[0]
    best = max(score.values())
    return ss[first] if score[first] == best else ss[next(r for r in reps if score[r] == best)]


def make(name: str) -> loop.Made:
    """Return the pick of each item for the variant "ask"; other variants as in T72."""
    if name != "ask":
        return BASE(name)
    old = BASE("base")
    with ThreadPoolExecutor(8) as ex:
        return dict(zip(old, ex.map(lambda i: pick(i, old[i]), old), strict=True))


loop.make = make
loop.VARIANTS["ask"] = ()

if __name__ == "__main__":
    lines = loop.main("ask", None)
    text = "\n".join([f"# T82 design picked by questions on Z3 instances: {loop.RUN}, tuning "
                      "split", "", *lines[:-2],
                      f"Judge answers: {dict(sorted(STATS.items()))}.", "",
                      lines[-1]])  # fmt: skip
    Path("results/summaries/t82_ask.md").write_text(text + "\n")
    print(text)
