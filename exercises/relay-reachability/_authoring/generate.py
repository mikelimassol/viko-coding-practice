"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [{"ranges": [2, 3, 1, 1, 4]}, {"ranges": [1, 2, 0, 0, 5]}]
    chains = [
        [0],
        [9],
        [0, 5],
        [1, 0],
        [5, 0, 0],
        [1, 1, 1, 1],
        [2, 0, 0],
        [2, 0, 0, 1],
        [3, 2, 1, 0, 4],
        # The longest first hop is not the best one.
        [3, 4, 1, 1, 0, 0],
        [2, 9, 0, 0, 0, 0, 0],
    ]
    for _ in range(16):
        length = rng.randint(4, 14)
        chains.append([rng.choice([0, 1, 1, 2, 3, 4]) for _ in range(length)])
    small = [{"ranges": chain} for chain in chains]
    # Every relay reaches thousands of others.
    strong = [rng.randint(1_500, 2_000) for _ in range(20_000)]
    stopped = [rng.randint(1_500, 2_000) for _ in range(15_000)]
    stopped += [0] * 5_000
    # Thousands of hops before the strong ones.
    weak = [rng.randint(1, 3) for _ in range(10_000)]
    weak += [rng.randint(1_500, 2_000) for _ in range(10_000)]
    large = [{"ranges": strong}, {"ranges": stopped}, {"ranges": weak}]
    return {"samples": samples, "small": small, "large": large}
