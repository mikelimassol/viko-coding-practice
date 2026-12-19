"""Inputs only: the expected values come from solution.py."""

import random


def street(length, buildings):
    return {"length": length, "buildings": buildings}


def random_street(rng, length, count, longest):
    places = sorted(rng.sample(range(1, length), k=count))
    return street(length, [[place, rng.randint(1, longest)] for place in places])


def generate(seed):
    rng = random.Random(seed)
    samples = [street(10, [[2, 3], [5, 1], [6, 4]]), street(8, [[4, 2]])]
    small = [
        street(5, []),
        street(2, [[1, 1]]),
        street(10, [[1, 5], [9, 5]]),
        street(10, [[4, 1], [6, 1]]),
        # The one with the fewest days isn't the last one.
        street(100, [[10, 4], [50, 5], [90, 5]]),
        street(100, [[1, 3], [49, 4], [51, 4], [99, 4]]),
        # All the same, so the one in the middle should be the last.
        street(16, [[2, 1], [4, 1], [6, 1], [8, 1], [10, 1], [12, 1], [14, 1]]),
        street(50, [[1, 9], [2, 8], [3, 7], [4, 6], [5, 5]]),
        street(50, [[10, 1], [20, 2], [30, 4], [40, 8]]),
    ]
    # The best last building doesn't move along with the ends.
    small.append(street(30, [[8, 11], [26, 7], [27, 2]]))
    for _ in range(14):
        small.append(
            random_street(
                rng, rng.randint(8, 40), rng.randint(3, 6), rng.choice([3, 20])
            )
        )
    large = [random_street(rng, 10_000, 70, 100), random_street(rng, 900, 69, 4)]
    return {"samples": samples, "small": small, "large": large}
