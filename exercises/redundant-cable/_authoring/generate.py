"""Inputs only: the expected values come from solution.py."""

import random


def office(computers, cables):
    return {"computers": computers, "cables": cables}


def backwards(rng, size, total):
    # A line of numbers, joined from its end to its start. Some pairs in between go
    # all the way along the line so far.
    pairs = []
    for n in range(size - 2, -1, -1):
        pairs.append(rng.choice([[n, n + 1], [n + 1, n]]))
        if n % 300 == 0:
            pairs.append([size - 1, n])
    while len(pairs) < total:
        pairs.append([size - 1, rng.randrange(size // 10)])
    return pairs


def generate(seed):
    rng = random.Random(seed)
    samples = [
        office(4, [[0, 1], [1, 2], [2, 0], [2, 3]]),
        office(3, [[0, 1], [1, 0], [2, 2]]),
    ]
    small = [
        office(1, []),
        office(1, [[0, 0], [0, 0]]),
        office(5, []),
        office(2, [[1, 0]]),
        office(4, [[0, 1], [2, 3], [1, 2], [0, 3]]),
        office(6, [[0, 1], [1, 2], [3, 4], [4, 5], [5, 3], [2, 0], [0, 5], [1, 4]]),
        office(5, [[4, 3], [3, 2], [2, 1], [1, 0], [0, 4]]),
    ]
    for _ in range(14):
        computers = rng.randint(2, 9)
        cables = [
            [rng.randrange(computers), rng.randrange(computers)]
            for _ in range(rng.randint(2, 12))
        ]
        small.append(office(computers, cables))
    # Two groups that each grow around one computer, one with its cables turned round.
    count = 4_900
    growing = []
    for n in range(1, count):
        growing += [[0, n], [count + n, count]]
    growing += [[0, count], [count, 0]]
    mixed = [[rng.randrange(10_000), rng.randrange(10_000)] for _ in range(10_000)]
    large = [
        office(10_000, growing),
        office(10_000, mixed),
        office(5_000, backwards(rng, 5_000, 10_000)),
    ]
    return {"samples": samples, "small": small, "large": large}
