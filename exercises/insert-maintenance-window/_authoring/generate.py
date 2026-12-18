"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)

    def schedule(count, gap, longest, spread):
        windows = []
        time = rng.randint(0, spread)
        for _ in range(count):
            end = time + rng.randint(1, longest)
            windows.append([time, end])
            time = end + gap + rng.randint(0, spread)
        return windows

    samples = [
        {
            "windows": [[0, 30], [100, 120], [200, 260]],
            "new_window": [110, 150],
            "gap": 10,
        },
        {"windows": [[0, 30], [60, 90]], "new_window": [35, 50], "gap": 15},
    ]
    small = [
        {"windows": [], "new_window": [5, 10], "gap": 5},
        {"windows": [[10, 20]], "new_window": [0, 5], "gap": 5},
        {"windows": [[10, 20]], "new_window": [0, 6], "gap": 5},
        {"windows": [[10, 20]], "new_window": [25, 30], "gap": 5},
        {"windows": [[10, 20]], "new_window": [20, 30], "gap": 1},
        {"windows": [[0, 100]], "new_window": [40, 50], "gap": 10},
        {"windows": [[10, 20], [30, 40], [50, 60]], "new_window": [0, 99], "gap": 10},
    ]
    for _ in range(16):
        gap = rng.randint(1, 5)
        windows = schedule(rng.randint(1, 7), gap, 6, 6)
        start = rng.randint(0, windows[-1][1] + 4)
        small.append(
            {"windows": windows, "new_window": [start, start + rng.randint(1, 15)], "gap": gap}
        )
    windows = schedule(6_000, 10, 200, 200)
    middle = windows[3_000][0]
    large = [{"windows": windows, "new_window": [middle, middle + 5_000], "gap": 10}]
    return {"samples": samples, "small": small, "large": large}
