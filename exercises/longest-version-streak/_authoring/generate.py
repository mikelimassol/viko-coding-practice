"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"versions": [7, 3, 4, 12, 5, 11, 10, 4]},
        {"versions": [8, 8, 2]},
    ]
    small = [
        {"versions": []},
        {"versions": [5]},
        {"versions": [4, 4, 4]},
        {"versions": [1, 2, 3, 4]},
        {"versions": [9, 1, 8, 2]},
        {"versions": [2, 1, 2, 3, 2, 10, 11, 12, 13]},
        {"versions": [1_000_000_000, 999_999_999, 1]},
    ]
    for _ in range(12):
        top = rng.randint(5, 25)
        size = rng.randint(3, 16)
        small.append({"versions": [rng.randint(1, top) for _ in range(size)]})
    # One very long streak, so counting it again from every version is slow.
    versions = list(range(500_000, 518_000))
    versions += [rng.randint(1, 1_000_000_000) for _ in range(2_000)]
    rng.shuffle(versions)
    # The start of a long streak, stored many times.
    repeated = [500_000] * 10_000 + list(range(500_000, 510_000))
    rng.shuffle(repeated)
    large = [{"versions": versions}, {"versions": repeated}]
    return {"samples": samples, "small": small, "large": large}
