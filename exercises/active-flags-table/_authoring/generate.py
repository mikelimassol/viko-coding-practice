"""Inputs only: the expected values come from solution.py."""

import random


def plan(loads, ranges):
    return {"loads": loads, "ranges": ranges}


def random_plan(rng, flags, count, highest):
    ranges = [sorted(rng.randrange(2**flags) for _ in range(2)) for _ in range(count)]
    return plan([rng.randint(0, highest) for _ in range(flags)], ranges)


def generate(seed):
    rng = random.Random(seed)
    samples = [
        plan([1, 10, 100], [[3, 3], [0, 2], [5, 7]]),
        plan([4], [[0, 0], [0, 1]]),
    ]
    small = [
        plan([0, 0], [[0, 3]]),
        plan([7, 5], [[1, 1], [2, 2], [3, 3], [0, 0]]),
        plan([7, 5], [[0, 3], [0, 3], [1, 2]]),
        # The order of the loads matters.
        plan([1, 2, 3, 4], [[1, 1], [8, 8], [10, 10], [12, 15]]),
        plan([1_000] * 5, [[0, 31], [16, 31], [0, 15], [31, 31]]),
        plan([1, 1, 1, 1, 1, 1], [[0, 63], [7, 8], [32, 33]]),
        plan([0, 0, 9], [[0, 3], [3, 4], [4, 7]]),
    ]
    small += [
        random_plan(rng, flags, 6, 20) for flags in (1, 2, 3, 3, 4, 4, 5, 5, 6, 7, 8)
    ]
    large = [random_plan(rng, 18, 2_000, 1_000), random_plan(rng, 17, 2_000, 1)]
    return {"samples": samples, "small": small, "large": large}
