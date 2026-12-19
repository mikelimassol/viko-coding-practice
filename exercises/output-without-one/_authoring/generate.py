"""Inputs only: the expected values come from solution.py."""

import random


def factory(start, factors):
    return {"start": start, "factors": factors}


def generate(seed):
    rng = random.Random(seed)
    # Even factors and multiples of 5 soon turn the last four digits into 0000.
    odd = [factor for factor in range(1, 100, 2) if factor % 5]
    samples = [factory(5, [2, 3, 4]), factory(7, [100, 9, 30])]
    small = [
        factory(42, [9]),
        factory(42, [0]),
        factory(1, [1, 1, 1]),
        factory(3, [7, 0, 9, 11]),
        factory(3, [7, 0, 9, 0]),
        factory(1_000, [10, 3, 7]),
        factory(1_000, [73, 99]),
        factory(1, [100, 100, 100]),
        factory(9, [2, 2, 2, 2, 5, 5, 5, 5]),
        factory(11, [5, 5, 5, 5, 3, 16]),
    ]
    for _ in range(12):
        factors = rng.choices([*odd, 2, 4, 5], k=rng.randint(4, 12))
        small.append(factory(rng.randint(1, 1_000), factors))
    large = []
    for _ in range(2):
        factors = rng.choices(odd, k=10_000)
        for machine, factor in zip(rng.sample(range(10_000), k=3), (2, 5, 6)):
            factors[machine] = factor
        large.append(factory(rng.choice(odd), factors))
    return {"samples": samples, "small": small, "large": large}
