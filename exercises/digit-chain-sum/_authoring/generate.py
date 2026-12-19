"""Inputs only: the expected values come from solution.py."""

import random


def tablets(first, second, base):
    return {"first": {"$list": first}, "second": {"$list": second}, "base": base}


def digits(rng, count, base):
    return [*(rng.randrange(base) for _ in range(count - 1)), rng.randint(1, base - 1)]


def generate(seed):
    rng = random.Random(seed)
    samples = [tablets([6, 4], [5, 3, 1], 7), tablets([9, 9], [1], 10)]
    small = [
        tablets([0], [0], 10),
        tablets([0], [3, 0, 1], 10),
        tablets([4], [5], 10),
        tablets([5], [5], 10),
        tablets([1], [1], 2),
        tablets([1], [1, 1, 1, 1], 2),
        tablets([1, 1, 1, 1], [1], 2),
        tablets([0, 5], [0, 5], 10),
        tablets([0, 0, 1], [9, 9], 10),
        tablets([59, 59], [59], 60),
        tablets([99, 12], [99, 99, 99], 100),
        tablets([12, 3], [8, 20], 60),
    ]
    for _ in range(12):
        base = rng.choice([2, 3, 10, 12, 20, 60, 100])
        first = digits(rng, rng.randint(1, 7), base)
        small.append(tablets(first, digits(rng, rng.randint(1, 7), base), base))
    large = [
        tablets(digits(rng, 20_000, 60), digits(rng, 20_000, 60), 60),
        # The 1 is carried all the way to the end.
        tablets([99] * 20_000, [1], 100),
    ]
    return {"samples": samples, "small": small, "large": large}
