"""Inputs only: the expected values come from solution.py."""

import random


def flood(first, second, moments):
    return {"first": first, "second": second, "moments": moments}


def every_moment(first, second):
    pairs = [[a, b] for a in range(len(first) + 1) for b in range(len(second) + 1)]
    return flood(first, second, pairs[1:])


def readings(rng, count, top):
    return sorted(rng.randint(0, top) for _ in range(count))


def generate(seed):
    rng = random.Random(seed)
    samples = [
        flood([10, 40, 50], [20, 30, 60], [[3, 0], [2, 3], [3, 3]]),
        flood([5, 5], [1, 2, 9], [[1, 1], [0, 2], [2, 3]]),
    ]
    small = [
        flood([7], [], [[1, 0]]),
        flood([], [7], [[0, 1]]),
        every_moment([], [1, 2, 3, 4]),
        every_moment([4], [4]),
        every_moment([1, 2], [3, 4]),
        every_moment([3, 4], [1, 2]),
        every_moment([0, 0, 0], [0, 0]),
        every_moment([1, 9], [2, 3, 4, 5, 6, 7]),
        every_moment([5], [1, 2, 3, 4, 6, 7, 8, 9]),
    ]
    for _ in range(12):
        top = rng.choice([4, 50])
        first = readings(rng, rng.randint(0, 6), top)
        second = readings(rng, rng.randint(1, 6), top)
        small.append(every_moment(first, second))
    large = []
    for start in (0, 400_000):
        first = readings(rng, 10_000, 600_000)
        second = [start + level for level in readings(rng, 10_000, 600_000)]
        moments = [
            [rng.randint(4_000, 10_000), rng.randint(4_000, 10_000)]
            for _ in range(3_000)
        ]
        large.append(flood(first, second, moments))
    return {"samples": samples, "small": small, "large": large}
