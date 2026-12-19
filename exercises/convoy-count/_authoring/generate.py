"""Inputs only: the expected values come from solution.py."""

import random


def canal(length, boats):
    return {"length": length, "boats": boats}


def random_boats(rng, length, count, speeds):
    positions = rng.sample(range(length), k=count)
    return [[position, rng.choice(speeds)] for position in positions]


def generate(seed):
    rng = random.Random(seed)
    samples = [
        canal(120, [[0, 20], [90, 5], [60, 15], [40, 10]]),
        canal(100, [[50, 10], [0, 20], [20, 10]]),
    ]
    small = [
        canal(10, []),
        canal(1, [[0, 1]]),
        canal(10, [[3, 5]]),
        canal(10, [[0, 1], [9, 1]]),
        # Exactly at the lock, and just too late for it.
        canal(12, [[0, 4], [6, 2]]),
        canal(13, [[0, 4], [7, 2]]),
        # Nearly the same time, and the same time with different speeds.
        canal(99, [[0, 100], [1, 99]]),
        canal(50, [[0, 50], [1, 49]]),
        canal(70, [[0, 70], [10, 60], [20, 50], [63, 7]]),
        # A slow boat behind a fast one does not join it.
        canal(100, [[0, 1], [50, 100], [99, 1]]),
        # The second boat is slowed down, and then the third one catches it.
        canal(100, [[80, 1], [60, 50], [0, 6]]),
        # One boat is in the way of all the others.
        canal(30, [[29, 1], [5, 25], [4, 26], [3, 27], [2, 99]]),
        canal(1_000_000, [[0, 100], [1, 99], [10_000, 99], [999_999, 1]]),
    ]
    for _ in range(14):
        length = rng.randint(12, 60)
        small.append(
            canal(length, random_boats(rng, length, rng.randint(4, 10), range(1, 9)))
        )
    # Many small convoys, because the boats are about equally fast, and a few big ones.
    similar = [
        [position * 83, rng.choice([50, 50, 50, 51])] for position in range(12_000)
    ]
    rng.shuffle(similar)
    mixed = random_boats(rng, 1_000_000, 12_000, range(1, 101))
    large = [canal(1_000_000, similar), canal(1_000_000, mixed)]
    return {"samples": samples, "small": small, "large": large}
