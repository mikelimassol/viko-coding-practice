"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"prices": [300, 500, 800, 1200], "budget": 1400},
        {"prices": [200, 400, 600, 800], "budget": 1000},
    ]
    small = [
        {"prices": [], "budget": 100},
        {"prices": [50], "budget": 100},
        {"prices": [50, 50], "budget": 100},
        {"prices": [60, 60], "budget": 100},
        {"prices": [10, 20, 30], "budget": 1000},
        {"prices": [5, 5, 5, 5], "budget": 10},
    ]
    for _ in range(14):
        prices = sorted(rng.randint(1, 30) for _ in range(rng.randint(2, 12)))
        small.append({"prices": prices, "budget": rng.randint(2, 60)})
    prices = sorted(rng.randint(1, 10_000_000) for _ in range(20_000))
    large = [{"prices": prices, "budget": 9_999_999}]
    return {"samples": samples, "small": small, "large": large}
