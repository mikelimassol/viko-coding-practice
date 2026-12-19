"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [{"heights": [3, 0, 2, 0, 4]}, {"heights": [1, 2, 3]}]
    small = [
        {"heights": []},
        {"heights": [5]},
        {"heights": [5, 1]},
        {"heights": [4, 4, 4]},
        {"heights": [5, 3, 1]},
        {"heights": [2, 0, 2]},
        {"heights": [0, 2, 0]},
        {"heights": [5, 1, 3, 1, 5]},
        {"heights": [2, 0, 1, 0, 9, 7, 8]},
        {"heights": [9, 7, 8, 0, 1, 0, 2]},
    ]
    for _ in range(12):
        size = rng.randint(4, 14)
        small.append({"heights": [rng.randint(0, 8) for _ in range(size)]})
    large = [{"heights": [rng.randint(0, 10_000) for _ in range(20_000)]}]
    return {"samples": samples, "small": small, "large": large}
