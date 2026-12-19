"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [{"prices": [5, 3, 4, 4, 2, 6]}, {"prices": [9, 7, 4]}]
    prices = [
        [],
        [8],
        [3, 3, 3, 3],
        [1, 2, 3, 4, 5],
        [5, 4, 3, 2, 1],
        [2, 9, 3, 8, 4, 7],
        [10, 1, 2, 11, 3],
        [4, 5, 6, 1, 2, 3],
        [1, 5, 2, 5, 3, 5, 4],
        [7, 7, 1, 7, 2, 2, 7],
    ]
    for highest in (5, 9, 30, 1_000_000):
        for _ in range(4):
            prices.append([rng.randint(1, highest) for _ in range(rng.randint(5, 30))])
    # One price that rises for a long time, twice, and one that jumps around.
    rising = [
        first + 20 * day + rng.randint(0, 60)
        for first in (500_000, 1)
        for day in range(10_000)
    ]
    jumping = [rng.randint(1, 1_000_000) for _ in range(20_000)]
    small = [{"prices": case} for case in prices]
    return {
        "samples": samples,
        "small": small,
        "large": [{"prices": rising}, {"prices": jumping}],
    }
