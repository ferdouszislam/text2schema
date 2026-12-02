"""A pass rate from a model judge, corrected with labels from a person (T101).

The items are in strata. In each stratum a random sample has labels from a person (True: the
item is correct). The estimate of the share of correct items is
    (known + sum over strata of N_s * mean of the labels of s) / total,
where N_s is the number of items in stratum s, known is the number of items that are correct
with no label (for example a schema with no difference from gold), and total is the number of
all items (items that are wrong with no label, such as "no schema", are in total only).
With the strata "the judge passes" and "the judge fails", this corrects the judge: the labels
measure how often each verdict of the judge is right. The interval comes from a bootstrap that
draws the labels of each stratum again.
"""

import random


def calibrated(strata: list[tuple[int, list[bool]]], known: int, total: int, reps: int = 10000,
               seed: int = 0) -> tuple[float, float, float]:  # fmt: skip
    """Return the estimate and its 95% bootstrap interval (low, high).

    Args:
        strata: For each stratum, its size and the labels of its sample.
        known: The number of items that are correct with no label.
        total: The number of all items.
        reps: The number of bootstrap draws.
        seed: The seed of the bootstrap.

    Raises:
        ValueError: A stratum has items and no label, or the sizes are more than total.
    """
    if any(n and not xs for n, xs in strata) or known + sum(n for n, _ in strata) > total:
        raise ValueError("each stratum with items needs labels, and the sizes must fit in total")

    def rate(samples: list[list[bool]]) -> float:
        got = sum(n * sum(xs) / len(xs) for (n, _), xs in zip(strata, samples, strict=True) if n)
        return (known + got) / total

    rng = random.Random(seed)
    draws = sorted(rate([rng.choices(xs, k=len(xs)) if xs else xs for _, xs in strata])
                   for _ in range(reps))  # fmt: skip
    return rate([xs for _, xs in strata]), draws[int(0.025 * reps)], draws[int(0.975 * reps) - 1]
