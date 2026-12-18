"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"depots": [[5, 5], [1, 0], [0, 3]], "van": [0, 0], "k": 2},
        {"depots": [[2, 4], [4, 2], [3, 3], [0, 2]], "van": [2, 2], "k": 3},
    ]
    small = [
        {"depots": [[7, 7]], "van": [0, 0], "k": 1},
        {"depots": [[1, 1], [1, 1], [1, 1]], "van": [1, 1], "k": 2},
        {"depots": [[0, 5], [3, 4], [4, 3], [5, 0]], "van": [0, 0], "k": 4},
        {"depots": [[-3, 0], [3, 0], [0, -2]], "van": [0, 0], "k": 2},
        {"depots": [[10_000, 10_000], [-10_000, -10_000]], "van": [9_999, 9_999], "k": 2},
    ]
    for _ in range(14):
        depots = [[rng.randint(-4, 4), rng.randint(-4, 4)] for _ in range(rng.randint(1, 10))]
        van = [rng.randint(-4, 4), rng.randint(-4, 4)]
        small.append({"depots": depots, "van": van, "k": rng.randint(1, len(depots))})
    depots = [
        [rng.randint(-10_000, 10_000), rng.randint(-10_000, 10_000)] for _ in range(12_000)
    ]
    large = [{"depots": depots, "van": [125, -340], "k": 3_000}]
    return {"samples": samples, "small": small, "large": large}
