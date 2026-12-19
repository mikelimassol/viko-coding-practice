"""Inputs only: the expected values come from solution.py."""

import random


def railway(signals, lamps):
    return {"signals": signals, "lamps": lamps}


def generate(seed):
    rng = random.Random(seed)
    samples = [railway([1, 6, 15], 4), railway([4, 4], 3)]
    small = [
        railway([], 5),
        railway([0, 1], 1),
        railway([0, 1, 2, 3], 2),
        railway([0], 8),
        railway([1], 8),
        # The same number with more lamps.
        railway([5], 3),
        railway([5], 4),
        railway([5], 7),
        railway(list(range(16)), 4),
        railway([128, 127, 85, 170], 8),
    ]
    for _ in range(10):
        lamps = rng.randint(2, 7)
        small.append(railway([rng.randrange(2**lamps) for _ in range(5)], lamps))
    large = [
        railway([rng.randrange(2**32) for _ in range(10_000)], 32),
        railway([2**59, 2**60 - 1, 1, 3**37, 12_345], 60),
    ]
    return {"samples": samples, "small": small, "large": large}
