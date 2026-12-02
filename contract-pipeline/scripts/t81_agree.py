"""T81: do the nine designs of an item agree under Z3, and is a right design among them? Tuning.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t81_agree.py
The nine designs of an item are the stored C5-GEPA design, the T62 samples 1 to 4 and the 4
T68 directed designs (cached). The frozen rubric judge (T55, as in T72) gives each design a
judged pass; a missing design fails. Two designs are equivalent when the name alignment (T34
content matching) matches every table and column in both directions and the two-sided Z3 check
(k = 3) finds no rule of one design that the other does not enforce. NOT NULL rules are not
compared (the judge units do not have them). The classes are made greedily: a design joins the
first class whose first design is equivalent to it.
The report gives:
  gap      the judged pass of the stored design and of the best of nine (a design passes)
  vote     the judged pass of the pick from the largest class (a tie goes to the class of the
           stored design, then to the first class), with a paired McNemar test against stored
  signal   the judged pass of the stored design by the size of its class (does agreement
           predict a pass?)
Verdicts go to results/summaries/t81_agree.json; the report to t81_agree.md.
"""

import json
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import t72_loop as loop
from t30_compile_contract import EMBED, mcnemar
from t62_consensus import K, sample
from t68_diverse import DIRECTIVES, directed

from t2s.align import align, project_with_drops, restrict
from t2s.model import NotNull, Schema
from t2s.verify.check import check_contracts

OUT = Path("results/summaries/t81_agree")


def covers(a: Schema, b: Schema) -> bool:
    """Return True when every table and column of a and b match and b enforces each rule of a."""
    al = align(a, b, EMBED, content=True)
    if al.extra or al.missing:
        return False
    spec, _ = project_with_drops(b.as_contract(), al, a)
    impl, _ = restrict(a.as_contract(), {p for p, _ in al.pairs})
    res = check_contracts(impl, spec, 3, 10)
    return not res.timeouts and all(isinstance(v.constraint, NotNull) for v in res.violations)


def classes(ss: list[Schema | None]) -> list[int]:
    """Return the class of each design; a missing design gets -1."""
    firsts: list[Schema] = []
    out = []
    for s in ss:
        if s is None:
            out.append(-1)
            continue
        hit = next((c for c, f in enumerate(firsts) if covers(s, f) and covers(f, s)), None)
        if hit is None:
            firsts.append(s)
            hit = len(firsts) - 1
        out.append(hit)
    return out


def one(iid: str, stored: Schema | None) -> dict[str, list[float]]:
    """Return the judged pass and the class of each of the nine designs of one item."""
    ss = [stored] + [sample(iid, k) for k in range(1, K)] + [directed(iid, d) for d in DIRECTIVES]
    ss = [s if s and s.tables else None for s in ss]
    return {"judged": [loop.verdict(iid, s)["judged"] for s in ss], "cls": classes(ss)}


def vote(cls: list[int]) -> int:
    """Return the index of the pick: the first design of the largest class."""
    sizes = {c: cls.count(c) for c in cls if c >= 0}
    if not sizes:
        return 0
    best = max(sizes.values())
    c = cls[0] if sizes.get(cls[0]) == best else next(c for c in cls if sizes.get(c) == best)
    return cls.index(c)


def size_of(cls: list[float]) -> int:
    """Return the size of the class of the stored design; 0 when there is no stored design."""
    return cls.count(cls[0]) if cls[0] >= 0 else 0


def report(res: dict[str, dict[str, list[float]]]) -> list[str]:
    """Return the report lines: gap, vote and signal."""
    n = len(res)
    st = [r["judged"][0] for r in res.values()]
    best = [max(r["judged"]) for r in res.values()]
    pk = [r["judged"][vote([int(c) for c in r["cls"]])] for r in res.values()]
    lost = sum(a > b for a, b in zip(st, pk, strict=True))
    won = sum(b > a for a, b in zip(st, pk, strict=True))
    lines = [f"Items {n}. Judged pass: stored {sum(st) / n:.3f}, best of nine {sum(best) / n:.3f} "
             f"(stored fails and another design passes: {sum(b > a for a, b in zip(st, best, strict=True))}).",  # noqa: E501
             f"Mean designs that pass per item: {sum(sum(r['judged']) for r in res.values()) / n:.2f} of 9.",  # noqa: E501
             f"Vote (largest Z3 class): judged pass {sum(pk) / n:.3f}; picks not stored "
             f"{sum(vote([int(c) for c in r['cls']]) != 0 for r in res.values())}; against stored "
             f"lost {lost}, gained {won}, p = {mcnemar(lost, won):.4f}.", "",
             "| size of the class of the stored design | items | judged pass of stored | "
             "best of nine |", "|---|---|---|---|"]  # fmt: skip
    for size in range(10):
        part = [r for r in res.values() if size_of(r["cls"]) == size]
        if part:
            m = len(part)
            lines.append(f"| {size} | {m} | {sum(r['judged'][0] for r in part) / m:.3f} | "
                         f"{sum(max(r['judged']) for r in part) / m:.3f} |")  # fmt: skip
    for name, lo, hi in (("1 to 3", 1, 3), ("4 to 9", 4, 9)):
        part = [r for r in res.values() if lo <= size_of(r["cls"]) <= hi]
        lines.append(f"| {name} | {len(part)} | "
                     f"{sum(r['judged'][0] for r in part) / len(part):.3f} | "
                     f"{sum(max(r['judged']) for r in part) / len(part):.3f} |")  # fmt: skip
    nc = [len({c for c in r["cls"] if c >= 0}) for r in res.values()]
    lines += ["", f"Classes per item: mean {sum(nc) / n:.2f}; items with one class {nc.count(1)}."]
    return lines


def main() -> list[str]:
    made = loop.make("base")
    with ThreadPoolExecutor(16) as ex:
        res = dict(zip(made, ex.map(lambda i: one(i, made[i]), made), strict=True))
    OUT.with_suffix(".json").write_text(json.dumps(res, indent=0))
    return report(res)


if __name__ == "__main__":
    s = next(x for x in loop.make("base").values() if x)
    assert covers(s, s), "a design must be equivalent to itself"
    text = "\n".join([f"# T81 Z3 agreement of nine designs: {loop.RUN}, tuning split", "",
                      *main()])  # fmt: skip
    OUT.with_suffix(".md").write_text(text + "\n")
    print(text)
