"""Inputs only: the expected values come from solution.py."""

import random


def queue(jobs, n):
    return {"jobs": {"$list": jobs}, "n": n}


def generate(seed):
    rng = random.Random(seed)
    samples = [queue([21, 22, 23, 24], 2), queue([5, 6], 3)]
    small = [
        queue([], 1),
        queue([7], 1),
        queue([7], 2),
        queue([1, 2], 1),
        queue([1, 2], 2),
        queue([1, 2, 3], 3),
        queue([1, 2, 3], 4),
        queue([1, 2, 3], 1_000_000),
        queue([4, 4, 4, 5], 2),
    ]
    for _ in range(10):
        jobs = [rng.randint(1, 30) for _ in range(rng.randint(3, 10))]
        small.append(queue(jobs, rng.randint(1, len(jobs) + 1)))
    jobs = [rng.randint(1, 1_000_000) for _ in range(20_000)]
    large = [queue(jobs, 10_000)]
    return {"samples": samples, "small": small, "large": large}
