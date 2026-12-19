"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"changes": [500, -200, 300, -50], "periods": [[1, 3], [2, 2], [3, 6]]},
        {"changes": [100, 100, -300], "periods": [[1, 1], [1, 3], [5, 9]]},
    ]
    small = [
        {"changes": [], "periods": [[1, 5]]},
        {"changes": [10, 20], "periods": []},
        {"changes": [7], "periods": [[1, 1], [2, 2], [1, 2]]},
        {"changes": [0, 0, 0], "periods": [[1, 3], [2, 3]]},
        {"changes": [5, -5, 5, -5], "periods": [[1, 4], [4, 5], [1, 1_000_000]]},
    ]
    for _ in range(12):
        days = rng.randint(1, 10)
        periods = []
        for _ in range(rng.randint(1, 6)):
            first = rng.randint(1, days + 2)
            periods.append([first, rng.randint(first, days + 4)])
        changes = [rng.randint(-50, 50) for _ in range(days)]
        small.append({"changes": changes, "periods": periods})
    # Long periods, so adding each one up again is slow.
    changes = [rng.randint(-1_000, 1_000) for _ in range(20_000)]
    periods = [[rng.randint(1, 500), rng.randint(19_500, 20_100)] for _ in range(12_000)]
    large = [{"changes": changes, "periods": periods}]
    return {"samples": samples, "small": small, "large": large}
