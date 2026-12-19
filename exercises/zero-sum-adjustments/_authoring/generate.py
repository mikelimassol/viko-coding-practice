"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"amounts": [40, -10, -30, -10, 20, -30]},
        {"amounts": [0, 0, 0, 0]},
    ]
    small = [
        {"amounts": []},
        {"amounts": [0, 0]},
        {"amounts": [5, -5]},
        {"amounts": [1, 2, 3]},
        {"amounts": [-1, -2, -3]},
        {"amounts": [-4, 2, 2]},
        {"amounts": [-4, 2]},
        {"amounts": [8, -4, -4, -4, 8]},
        {"amounts": [0, 5, -5, 0, 5, -5]},
    ]
    for _ in range(12):
        top = rng.randint(3, 12)
        size = rng.randint(4, 14)
        small.append({"amounts": [rng.randint(-top, top) for _ in range(size)]})
    amounts = [rng.randint(-1_000_000, 1_000_000) for _ in range(1_200)]
    large = [{"amounts": amounts}]
    return {"samples": samples, "small": small, "large": large}
