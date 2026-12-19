"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [[1, 2, 3, 4, 5, 6, 7], [8, 9, 3, 5]]
    small = [list(range(1, length + 1)) for length in (0, 1, 2, 3, 5, 6, 8, 9, 10, 11)]
    small += [[4, 4, 4], [5, 6, 5, 6, 5, 6]]
    for _ in range(10):
        small.append([rng.randint(1, 30) for _ in range(rng.randint(5, 16))])
    large = [
        [rng.randint(1, 1_000_000) for _ in range(length)]
        for length in (19_999, 20_000)
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"songs": {"$list": songs}} for songs in group]
        for name, group in groups.items()
    }
