"""Inputs only: the expected values come from solution.py."""

import random


def feeds(*posts):
    return {"feeds": [{"$list": feed} for feed in posts]}


def generate(seed):
    rng = random.Random(seed)
    samples = [feeds([1, 4, 9], [2, 4], [3]), feeds([], [6, 6, 8])]
    small = [
        feeds(),
        feeds([]),
        feeds([], []),
        feeds([5]),
        feeds([5, 5, 5]),
        feeds([5], [5], [5]),
        feeds([1, 2, 3], [4, 5, 6]),
        feeds([4, 5, 6], [1, 2, 3]),
        feeds([1, 1_000_000], [], [999_999]),
        feeds([1, 3, 5, 7], [2], []),
    ]
    for _ in range(12):
        small.append(
            feeds(
                *(
                    sorted(rng.randint(1, 15) for _ in range(rng.randint(0, 5)))
                    for _ in range(rng.randint(2, 5))
                )
            )
        )
    # Many short feeds, so that looking at each feed for every post is slow.
    short = [sorted(rng.sample(range(1, 100_000), k=2)) for _ in range(10_000)]
    large = [feeds(*short)]
    return {"samples": samples, "small": small, "large": large}
