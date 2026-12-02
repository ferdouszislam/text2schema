"""T90: elicitation that tolerates wrong answers (vote thresholds, as in PICK, ECOOP 2026).

Run: source scripts/env.sh && PYTHONPATH=scripts uv run python scripts/t90_votes.py [test]
"test" runs the held-out split (run once) with D = 1 and the frozen D = 2 only; files then end
in _test.
The loop and the simulated user are those of T89 (gold answer with probability p, errors fixed
by p, seed, item and rule). In T83 one answer decides a pair of classes. Here each pair gets one
question per rule that only one of the two has (the Z3 instances of T83, in order), and each
answer is a vote against one of the two designs. A design leaves at D votes against it. When
the rules run out first, the design with more votes against it leaves; a tie keeps the first
design (the stored side). D = 1 is T83 and T89. D = 99 asks every rule and takes the majority.
The report gives, for each D and p, the judged pass with no limit on questions (mean over
seeds, lowest and highest) and the mean questions answered per item.
No LLM calls on the tuning split.
"""

import sys
from concurrent.futures import ThreadPoolExecutor
from functools import cache
from pathlib import Path
from statistics import mean

import t72_loop as loop
import t83_oracle as t83
import t89_noisy as t89
from t30_compile_contract import EMBED
from tqdm import tqdm  # type: ignore[import-untyped]

from t2s.align import align, project_with_drops, restrict
from t2s.model import Constraint, Inclusion, Key, Schema
from t2s.verify.check import check_contracts

DS = (1, 2, 3, 99)
PS = (0.6, 0.7, 0.8, 0.9, 1.0)
SEEDS = 5


@cache
def _diffs(xj: str, yj: str) -> tuple[tuple[Constraint, bool], ...]:
    x, y = Schema.model_validate_json(xj), Schema.model_validate_json(yj)
    al = align(x, y, EMBED, content=True)
    spec, _ = project_with_drops(y.as_contract(), al, x)
    impl, _ = restrict(x.as_contract(), {p for p, _ in al.pairs})
    vs = check_contracts(impl, spec, 3, 10).violations
    return tuple((v.constraint, v.direction == "too_weak") for v in vs
                 if isinstance(v.constraint, Key | Inclusion))  # fmt: skip


def voter(d: int):  # type: ignore[no-untyped-def]
    """Return a T83 loser function where a design leaves at d votes against it."""

    def loser(iid: str, x: Schema, y: Schema) -> int | None:
        votes = [0, 0]  # votes against x, against y
        for c, weak in _diffs(x.model_dump_json(), y.model_dump_json()):  # Z3 once per pair
            ans = t83.needed(iid, x, c)
            t83.STATS[str(ans)] += 1
            if ans is None:
                continue
            votes[int(ans != weak)] += 1  # as in T83: 0 = x leaves
            if max(votes) >= d:
                return 0 if votes[0] >= d else 1
        return None if not any(votes) else int(votes[0] <= votes[1])

    return loser


def run(made: loop.Made, d: int, p: float, seed: int, bar: tqdm) -> tuple[float, int]:
    """Return the judged pass with no question limit, and the questions answered."""
    t83.loser = voter(d)
    t83.needed = t89.user(p, seed)
    t83.STATS.clear()
    bar.set_postfix_str(f"D={d} p={p} seed={seed}")

    def one(i: str) -> list[float]:
        out = t83.picks(i, made[i])[1]
        bar.update()
        return out

    with ThreadPoolExecutor(8) as ex:
        res = list(ex.map(one, made))
    return mean(r[-1] for r in res), t83.STATS["True"] + t83.STATS["False"]


def main() -> list[str]:
    setattr(t83, "classes", t89.classes)  # noqa: B010 (t83 calls classes by name)
    made = loop.make("base")
    lines = ["| votes to leave (D) | " + " | ".join(f"p = {p:.1f}" for p in PS)
             + " | questions per item at p = 1 |", "|---" * (len(PS) + 2) + "|"]  # fmt: skip
    ds = (1, 2) if loop.HELD_OUT else DS  # held-out: baseline and the frozen D = 2
    bar = tqdm(total=len(ds) * (SEEDS * (len(PS) - 1) + 1) * len(made), desc="T90", unit="item")
    for d in ds:
        cells, asked = [], 0
        for p in PS:
            runs = [run(made, d, p, s, bar) for s in range(SEEDS if p < 1 else 1)]
            v = [r[0] for r in runs]
            cells.append(f"{mean(v):.3f} ({min(v):.2f}-{max(v):.2f})")
            asked = runs[-1][1]
        lines.append(f"| {d if d < 99 else 'all, majority'} | {' | '.join(cells)} | "
                     f"{asked / len(made):.2f} |")  # fmt: skip
        print(lines[-1], flush=True)
    return [*lines, "", f"Items {len(made)}; judged pass with no limit on questions; seeds per p "
            f"{SEEDS} (1 at p = 1); stored 0.750 on tuning (T81)."]  # fmt: skip


if __name__ == "__main__":
    loop.HELD_OUT = sys.argv[1:] == ["test"]
    tag = "_test" if loop.HELD_OUT else ""
    split = "held-out" if loop.HELD_OUT else "tuning"
    title = f"# T90 elicitation with vote thresholds and a user who errs: {loop.RUN}, {split} split"
    text = "\n".join([title, "", *main()])
    Path(f"results/summaries/t90_votes{tag}.md").write_text(text + "\n")
    print(text)
