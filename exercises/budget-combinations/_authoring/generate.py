"""Inputs only: the expected values come from solution.py."""

import random


def fair(prices, budget):
    return {"prices": prices, "budget": budget}


def generate(seed):
    rng = random.Random(seed)
    samples = [fair([5, 2, 3], 8), fair([4, 4], 8)]
    small = [
        fair([], 5),
        fair([5], 5),
        fair([5], 4),
        fair([5], 15),
        fair([1], 6),
        fair([2, 4, 6], 9),
        fair([7, 3, 7, 3], 13),
        # Sorted as numbers, not as text.
        fair([10, 2], 20),
        fair([9, 8, 7], 10),
    ]
    for _ in range(12):
        prices = [rng.randint(2, 9) for _ in range(rng.randint(2, 5))]
        small.append(fair(prices, rng.randint(6, 16)))
    large = [fair([23, 11, 17, 8, 13, 29, 19, 31], 150)]
    return {"samples": samples, "small": small, "large": large}
