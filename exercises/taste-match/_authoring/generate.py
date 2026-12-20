"""Inputs only: the expected values come from solution.py."""

import random


def ratings(rng, count, films):
    rated = sorted(rng.sample(films, k=count))
    return [[film, rng.randint(-5, 5)] for film in rated]


def pair(first, second):
    return {"first": first, "second": second}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        pair([[3, 5], [8, -2], [9, 4]], [[1, 4], [3, 2], [8, -1]]),
        pair([[2, 5], [4, 1]], [[3, 5]]),
    ]
    small = [
        pair([], []),
        pair([], [[1, 5]]),
        pair([[1, 5]], []),
        pair([[1, 5]], [[1, -5]]),
        pair([[1, 0]], [[1, 4]]),
        pair([[1, 0], [2, 3]], [[1, 0]]),
        # The products cancel out, and the sum goes back to 0 on the way.
        pair([[1, 2], [2, 3]], [[1, 3], [2, -2]]),
        pair([[1, 2], [2, 3], [5, 1]], [[1, 3], [2, -2], [5, 4]]),
        pair([[1, 5], [2, 5], [3, 5], [1_000_000, 2]], [[1_000_000, 3]]),
        pair([[1_000_000, 3]], [[1, 5], [2, 5], [1_000_000, -3]]),
        pair([[1, 1], [3, 1], [5, 1]], [[2, 1], [4, 1], [6, 1]]),
    ]
    for _ in range(12):
        films = range(1, rng.randint(9, 16))
        small.append(
            pair(
                ratings(rng, rng.randint(1, 8), films),
                ratings(rng, rng.randint(1, 8), films),
            )
        )
    large = [
        pair(
            ratings(rng, 10_000, range(1, 1_000_001)),
            ratings(rng, 10_000, range(1, 1_000_001)),
        ),
        pair(
            ratings(rng, 5_000, range(900_000, 907_501)),
            ratings(rng, 5_000, range(900_000, 907_501)),
        ),
    ]
    return {"samples": samples, "small": small, "large": large}
