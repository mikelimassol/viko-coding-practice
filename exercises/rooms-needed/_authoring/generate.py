"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)

    def day(count, latest, longest):
        starts = [rng.randint(0, latest) for _ in range(count)]
        return [[start, start + rng.randint(1, longest)] for start in starts]

    samples = [
        {"meetings": [[0, 30], [20, 50], [40, 60]]},
        {"meetings": [[60, 90], [0, 60]]},
    ]
    small = [
        {"meetings": [[5, 10]]},
        {"meetings": [[5, 10], [5, 10], [5, 10]]},
        {"meetings": [[0, 100], [10, 20], [20, 30], [30, 40]]},
        {"meetings": [[50, 60], [40, 55], [0, 10], [5, 8]]},
        {"meetings": [[0, 5], [5, 10], [10, 15]]},
        {"meetings": [[0, 1_000_000], [999_999, 1_000_000]]},
    ]
    small += [{"meetings": day(rng.randint(2, 12), 20, 8)} for _ in range(14)]
    large = [{"meetings": day(15_000, 90_000, 10_000)}]
    return {"samples": samples, "small": small, "large": large}
