"""Inputs only: the expected values come from solution.py."""

import random


def club(levels, size):
    return {"levels": levels, "size": size}


def members(rng, lowest, size):
    levels = [level for first in lowest for level in range(first, first + size)]
    rng.shuffle(levels)
    return levels


def generate(seed):
    rng = random.Random(seed)
    samples = [club([4, 2, 3, 3, 5, 4], 3), club([1, 2, 3, 5], 2)]
    small = [
        club([7], 1),
        club([7], 2),
        club([5, 5, 2], 1),
        club([1, 2, 3, 4, 5], 2),
        club([1, 1, 2, 2], 2),
        club([1, 1, 2, 2], 4),
        club([1, 2, 2, 3], 2),
        club([1, 2, 2, 2, 3, 3], 3),
        club([8, 9, 10, 11], 4),
        club([8, 9, 11, 12], 4),
        club([1, 2, 3, 3, 4, 5, 5, 6, 7], 3),
        club([999_999, 1_000_000], 2),
        club([1_000_000, 1_000_000], 2),
    ]
    for number in range(14):
        size = rng.randint(2, 4)
        lowest = [rng.randint(1, 9) for _ in range(rng.randint(2, 4))]
        levels = members(rng, lowest, size)
        if number % 3 == 0:
            levels[0] += 1
        small.append(club(levels, size))
    # Many climbers with the same level, and levels that are far apart.
    crowded = members(rng, [rng.randint(1, 10) for _ in range(2_000)], 10)
    spread = members(rng, [rng.randint(1, 900_000) for _ in range(4_999)], 4)
    # The last crew of all is not complete.
    spread += [999_990, 999_991, 999_992, 999_994]
    pairs = [1] * 10_000 + [2] * 10_000
    large = [club(crowded, 10), club(spread, 4), club(pairs, 2)]
    return {"samples": samples, "small": small, "large": large}
