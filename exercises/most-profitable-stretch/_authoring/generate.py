"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"results": [40, -70, 60, -10, 35, -90, 20]},
        {"results": [-30, -5, -20]},
    ]
    small = [
        [5],
        [-5],
        [0],
        [0, 0],
        [-3, 0, -3],
        [1, 2, 3],
        [0, 5, 0],
        # Days that add up to nothing make a stretch longer, not better.
        [5, -5, 5],
        [3, -3, 2, 1],
        [2, 1, -3, 3],
        [4, -1, -1, -1, 6],
        [-2, -2, -1, -1],
        [9, -10, 4, 5],
        [-1, 7, -8, 3, 3, -2, 3],
    ]
    for _ in range(14):
        top = rng.choice([3, 20])
        small.append([rng.randint(-top, top) for _ in range(rng.randint(6, 16))])
    # A season with as many good days as bad ones, and a mostly profitable one.
    large = [
        [rng.randint(lowest, 10_000) for _ in range(20_000)]
        for lowest in (-10_000, -5_000)
    ]
    return {
        "samples": samples,
        "small": [{"results": results} for results in small],
        "large": [{"results": results} for results in large],
    }
