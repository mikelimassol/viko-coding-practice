"""Inputs only: the expected values come from solution.py."""

import random


def log(trips, target):
    return {"trips": trips, "target": target}


def random_trips(rng, count, most):
    return [rng.choice([-1, 1]) * rng.randint(1, most) for _ in range(count)]


def generate(seed):
    rng = random.Random(seed)
    samples = [log([2, 3, -1, 1, 5], 5), log([4, -4, 4, -4], 0)]
    small = [
        log([], 0),
        log([5], 5),
        log([5], 0),
        log([5, 5], 5),
        log([5, 5], 10),
        log([1, 1, 1, 1], 2),
        log([-2, -3, 4, -4], -5),
        log([3, -3], 0),
        log([3, -3, 3], 3),
        log([7, -2, 2, -7, 7], 7),
        log([1, -1, 1, -1, 1, -1], 0),
        # A single trip with the right distance in the middle of a longer stretch.
        log([1, -1, 6, 2, -2], 6),
        log([10, 20, 30], 100),
    ]
    small += [
        log(random_trips(rng, rng.randint(5, 14), 4), rng.randint(-4, 4))
        for _ in range(12)
    ]
    large = [
        log(random_trips(rng, 40_000, 50), 37),
        # Up by one floor each time: the lift never comes back.
        log([1] * 40_000, 1_000),
        log([1, -1] * 20_000, 0),
    ]
    return {"samples": samples, "small": small, "large": large}
