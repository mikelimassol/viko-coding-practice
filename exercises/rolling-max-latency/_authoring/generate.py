"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"readings": [[0, 120], [10, 90], [20, 60], [30, 80]], "window": 20},
        {"readings": [[5, 50], [100, 20]], "window": 60},
    ]
    small = [
        {"readings": [], "window": 10},
        {"readings": [[3, 7]], "window": 1},
        {"readings": [[1, 9], [2, 8], [3, 7]], "window": 1},
        {"readings": [[1, 9], [2, 8], [3, 7]], "window": 2},
        {"readings": [[1, 5], [2, 5], [3, 5], [4, 1]], "window": 3},
        {"readings": [[0, 1], [1, 2], [2, 3]], "window": 1_000_000},
        {"readings": [[0, 9], [5, 1], [6, 4], [9, 2], [10, 3]], "window": 5},
    ]
    for _ in range(12):
        seconds = sorted(rng.sample(range(40), k=rng.randint(4, 14)))
        readings = [[second, rng.randint(1, 20)] for second in seconds]
        small.append({"readings": readings, "window": rng.randint(1, 25)})
    # Latencies that keep falling, so the highest one is always the next to expire.
    seconds = sorted(rng.sample(range(40_000), k=20_000))
    readings = [
        [second, 9_999 - index // 3 - rng.randint(0, 2)]
        for index, second in enumerate(seconds)
    ]
    large = [{"readings": readings, "window": 20_000}]
    return {"samples": samples, "small": small, "large": large}
