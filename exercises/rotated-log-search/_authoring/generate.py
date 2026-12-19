"""Inputs only: the expected values come from solution.py."""

import random


def rotated(rng, count, limit):
    log = sorted(rng.sample(range(limit + 1), k=count))
    oldest = rng.randrange(count)
    return log[oldest:] + log[:oldest]


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"log": [40, 55, 70, 10, 25], "times": [25, 30, 71, 5]},
        {"log": [3, 8], "times": [8, 4]},
    ]
    small = [
        {"log": [7], "times": [6, 7, 8]},
        {"log": [7], "times": []},
        {"log": [9, 2], "times": [0, 2, 3, 9, 10]},
        {"log": [1, 2, 3, 4], "times": [0, 1, 4, 5]},
        {"log": [2, 3, 4, 1], "times": [0, 1, 2, 4, 5]},
        {"log": [4, 1, 2, 3], "times": [0, 1, 3, 4, 5]},
        {"log": [1_000_000, 0], "times": [0, 1, 1_000_000]},
    ]
    for _ in range(12):
        log = rotated(rng, rng.randint(3, 12), 30)
        times = [rng.randint(0, 31) for _ in range(rng.randint(3, 8))]
        small.append({"log": log, "times": times})
    times = [rng.randint(0, 1_000_000) for _ in range(10_000)]
    large = [{"log": rotated(rng, 15_000, 1_000_000), "times": times}]
    return {"samples": samples, "small": small, "large": large}
