"""Inputs only: the expected values come from solution.py."""

import random


def till(coins, amount):
    return {"coins": coins, "amount": amount}


def generate(seed):
    rng = random.Random(seed)
    samples = [till([[1, 3], [2, 2]], 5), till([[5, 9]], 12)]
    small = [
        till([], 0),
        till([], 3),
        till([[4, 2]], 0),
        till([[4, 0]], 4),
        till([[4, 1]], 4),
        till([[4, 1]], 8),
        till([[7, 3]], 5),
        till([[1, 20], [2, 20], [5, 20]], 20),
        till([[1, 2], [2, 2], [5, 2]], 20),
        till([[10, 1], [5, 2], [2, 5], [1, 9]], 10),
    ]
    for _ in range(14):
        values = rng.sample(range(1, 9), k=rng.randint(2, 5))
        coins = [[value, rng.randint(0, 5)] for value in values]
        small.append(till(coins, rng.randint(4, 25)))
    values = rng.sample(range(1, 60), k=30)
    large = [till([[value, rng.randint(5, 20)] for value in values], 1_000)]
    return {"samples": samples, "small": small, "large": large}
