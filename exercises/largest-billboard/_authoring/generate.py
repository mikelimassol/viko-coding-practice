"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"heights": [2, 4, 4, 1, 8]},
        {"heights": [0, 0]},
    ]
    small = [
        {"heights": [0]},
        {"heights": [5]},
        {"heights": [3, 3, 3, 3]},
        {"heights": [1, 2, 3, 4, 5]},
        {"heights": [5, 4, 3, 2, 1]},
        {"heights": [4, 0, 4]},
        {"heights": [6, 2, 2]},
        {"heights": [2, 2, 0, 4, 0, 2, 2]},
        {"heights": [2, 1, 2]},
        {"heights": [20_000, 1, 20_000]},
    ]
    small += [
        {"heights": [rng.randint(0, 7) for _ in range(rng.randint(4, 14))]}
        for _ in range(14)
    ]
    # One wide hill, so most boards reach far to both sides.
    hill = list(range(1, 10_001))
    # Then a long row of equal heights.
    large = [{"heights": hill + hill[::-1]}, {"heights": [20_000] * 20_000}]
    return {"samples": samples, "small": small, "large": large}
