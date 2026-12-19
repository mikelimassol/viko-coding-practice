"""Inputs only: the expected values come from solution.py."""

import random


def shop(prices, card):
    return {"prices": prices, "card": card}


def generate(seed):
    rng = random.Random(seed)
    samples = [shop([30, 80, 45, 20, 70, 55], 100), shop([50, 60, 20], 100)]
    small = [
        shop([], 10),
        shop([5], 10),
        shop([5, 5], 10),
        shop([4, 5], 10),
        shop([1, 1], 2),
        shop([7, 3, 7, 7, 3], 10),
        shop([8, 8, 8, 2], 10),
        shop([1, 6, 4, 9], 10),
        shop([12, 10, 11], 10),
        shop([2, 5, 9, 5, 8], 10),
    ]
    for _ in range(14):
        prices = [rng.randint(1, 30) for _ in range(rng.randint(4, 14))]
        small.append(shop(prices, rng.randint(10, 50)))
    # Two even prices never add up to an odd amount.
    even = [2 * rng.randint(1, 500_000) for _ in range(20_000)]
    one_odd = [*even]
    one_odd[15_000] = 400_001
    card = one_odd[15_000] + one_odd[19_000]
    large = [shop(one_odd, card), shop(even, 900_001)]
    return {"samples": samples, "small": small, "large": large}
