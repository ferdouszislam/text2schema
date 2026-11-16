"""T89: how right must the user be? T83 with a simulated user who errs at random.

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t89_noisy.py [test]
"test" runs the held-out split (run once); files then end in _test.
The loop is that of T83. The simulated user gives the gold answer with probability p and the
other answer otherwise; a rule that gold cannot answer gets no answer, as in T83. The error of
each question is fixed by (p, seed, item, rule), so a run can be repeated. For each p the
report gives the judged pass (frozen rubric judge) after at most 1 and 2 questions and with no
limit, as the mean over SEEDS seeds with the lowest and the highest, and the mean items lost
and gained against the stored design with no limit. No LLM calls on the tuning split (the
nine designs and their verdicts are cached).
"""

import random
import sys
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from statistics import mean

import t72_loop as loop
import t83_oracle as t83
from t81_agree import classes as t81_classes

from t2s.model import Constraint, Schema

PS = (0.5, 0.6, 0.7, 0.8, 0.9, 1.0)
SEEDS = 5
GOLD = t83.needed


@cache
def _classes(key: tuple[str | None, ...]) -> tuple[int, ...]:
    return tuple(t81_classes([Schema.model_validate_json(k) if k else None for k in key]))


def classes(ss: list[Schema | None]) -> list[int]:
    """Return the T81 classes, computed once for each set of designs."""
    return list(_classes(tuple(s.model_dump_json() if s else None for s in ss)))


def user(p: float, seed: int):  # type: ignore[no-untyped-def]
    """Return an answer function that gives the gold answer with probability p."""

    def ask(iid: str, x: Schema, r: Constraint) -> bool | None:
        g = GOLD(iid, x, r)
        if g is None:
            return None
        return g if random.Random(f"{p} {seed} {iid} {r!r}").random() < p else not g

    return ask


def run(made: loop.Made, p: float, seed: int) -> list[list[float]]:
    """Return, per item, the judged pass of stored and of the pick after q questions (T83 QS)."""
    t83.needed = user(p, seed)
    with ThreadPoolExecutor(8) as ex:
        return list(ex.map(lambda i: t83.picks(i, made[i])[1], made))


def main() -> list[str]:
    setattr(t83, "classes", classes)  # noqa: B010 (t83 calls classes by name)
    made = loop.make("base")
    col = {q: t83.QS.index(q) + 1 for q in (1, 2, 99)}
    lines = ["| user right with p | at most 1 question | at most 2 | no limit | lost / gained "
             "(no limit, mean) |", "|---|---|---|---|---|"]  # fmt: skip
    for p in PS:
        runs = [run(made, p, s) for s in range(SEEDS if p < 1 else 1)]
        cells = []
        for q in (1, 2, 99):
            v = [mean(r[col[q]] for r in res) for res in runs]
            cells.append(f"{mean(v):.3f} ({min(v):.2f}-{max(v):.2f})")
        lost = mean(sum(r[0] > r[col[99]] for r in res) for res in runs)
        won = mean(sum(r[col[99]] > r[0] for r in res) for res in runs)
        lines.append(f"| {p:.1f} | {' | '.join(cells)} | {lost:.1f} / {won:.1f} |")
        print(lines[-1], flush=True)
    stored = mean(r[0] for r in runs[0])
    return [
        *lines,
        "",
        f"Items {len(made)}; stored {stored:.3f}; seeds per p {SEEDS} (1 at p = 1).",
    ]


if __name__ == "__main__":
    loop.HELD_OUT = sys.argv[1:] == ["test"]
    tag = "_test" if loop.HELD_OUT else ""
    split = "held-out" if loop.HELD_OUT else "tuning"
    title = f"# T89 elicitation with a user who errs at random: {loop.RUN}, {split} split"
    text = "\n".join([title, "", *main()])
    Path(f"results/summaries/t89_noisy{tag}.md").write_text(text + "\n")
    print(text)
