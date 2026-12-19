"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"readings": [180, 175, None, 180, 191]},
        {"readings": [50, 40, 30]},
    ]
    small = [
        {"readings": []},
        {"readings": [None]},
        {"readings": [0]},
        {"readings": [None, None, 5]},
        {"readings": [7, 7, 7, 8]},
        {"readings": [-5, 0, -3, None, 1]},
        {"readings": [-6_000, 6_000, -6_000, 6_000]},
        {"readings": [30, 20, 10, None, 15, 25, 35]},
    ]
    for _ in range(12):
        readings = [
            None if rng.random() < 0.2 else rng.randint(-8, 8)
            for _ in range(rng.randint(4, 14))
        ]
        small.append({"readings": readings})
    # It gets colder all the time, and the only warmer reading is the last one.
    readings = [5_999 - index // 2 for index in range(19_999)]
    large = [{"readings": [*readings, 6_000]}]
    return {"samples": samples, "small": small, "large": large}
