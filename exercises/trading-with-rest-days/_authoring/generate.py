"""Inputs only: the expected values come from solution.py."""

import random


def market(prices, rest):
    return {"prices": prices, "rest": rest}


def generate(seed):
    rng = random.Random(seed)
    samples = [market([2, 6, 1, 4, 9], 1), market([7, 5, 3], 0)]
    small = [
        market([5], 0),
        market([5], 3),
        market([1, 4], 2),
        market([4, 4, 4], 0),
        market([2, 3, 5, 6, 9], 0),
        market([2, 3, 5, 6, 9], 2),
        market([1, 5, 1, 5, 1, 5], 0),
        market([1, 5, 1, 5, 1, 5], 1),
        market([1, 5, 1, 5, 1, 5], 2),
        market([1, 5, 1, 5, 1, 5], 10_000),
        # Selling a day early is worth it, because of the rest.
        market([1, 8, 9, 2, 3, 12], 1),
        market([3, 9, 8, 1, 2, 10, 4], 2),
        market([6, 1, 3, 2, 4, 7, 5, 8], 3),
    ]
    for _ in range(14):
        prices = rng.choices(range(1, 12), k=rng.randint(4, 10))
        small.append(market(prices, rng.randint(0, 4)))
    large = [
        market(rng.choices(range(1, 100_001), k=10_000), 2),
        market([50_000 + day * 4 + rng.randint(0, 900) for day in range(10_000)], 40),
        market(rng.choices(range(1, 100_001), k=10_000), 2_500),
    ]
    return {"samples": samples, "small": small, "large": large}
