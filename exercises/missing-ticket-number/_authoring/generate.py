"""Inputs only: the expected values come from solution.py."""

import random


def evening(rng, first, sold, missing):
    tickets = [number for number in range(first, first + sold) if number not in missing]
    rng.shuffle(tickets)
    return {"tickets": tickets, "first": first}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"tickets": [13, 10, 14], "first": 10},
        {"tickets": [], "first": 7},
    ]
    small = [
        {"tickets": [1], "first": 1},
        {"tickets": [2], "first": 1},
        {"tickets": [3], "first": 1},
        # The first and the last one, and then two at each end.
        evening(rng, 5, 8, {5, 12}),
        evening(rng, 5, 8, {5, 6}),
        evening(rng, 5, 8, {11, 12}),
        evening(rng, 1, 9, {4, 5}),
        evening(rng, 999_999_990, 11, {999_999_991, 1_000_000_000}),
        # The numbers differ only in their highest bit.
        evening(rng, 1, 40, {1, 33}),
        evening(rng, 100, 30, {110, 126}),
    ]
    for _ in range(12):
        first, sold = rng.randint(1, 1_000), rng.randint(4, 20)
        missing = set(rng.sample(range(first, first + sold), k=2))
        small.append(evening(rng, first, sold, missing))
    large = [
        evening(rng, 1, 30_002, {15_500, 21_007}),
        evening(rng, 900_000, 30_002, {900_000, 915_001}),
    ]
    return {"samples": samples, "small": small, "large": large}
