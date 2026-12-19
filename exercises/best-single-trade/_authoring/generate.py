"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"prices": [310, 240, 290, 220, 260, 275]},
        {"prices": [300, 280, 280, 150]},
    ]
    small = [
        [],
        [5],
        [5, 5],
        [5, 6],
        [6, 5],
        # The lowest price comes too late.
        [5, 9, 1, 3],
        # The highest price comes too early.
        [10, 2, 6, 1, 4],
        [3, 3, 8, 8],
        [4, 9, 1, 6],
        [2, 7, 2, 7],
        [1, 2, 3, 4, 5],
        [7, 4, 4, 9, 3, 8],
    ]
    for _ in range(14):
        top = rng.choice([6, 30])
        small.append([rng.randint(1, top) for _ in range(rng.randint(5, 14))])
    # Prices that go up and down, that fall for most of the year, and that rise.
    wild = [rng.randint(1_000, 1_000_000) for _ in range(20_000)]
    falling = [900_000 - 40 * day + rng.randint(0, 500) for day in range(20_000)]
    falling[17_000] = 350_000
    rising = [100 + 4 * day + rng.randint(0, 500) for day in range(20_000)]
    return {
        "samples": samples,
        "small": [{"prices": prices} for prices in small],
        "large": [{"prices": wild}, {"prices": falling}, {"prices": rising}],
    }
