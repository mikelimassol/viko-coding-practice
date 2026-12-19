"""Inputs only: the expected values come from solution.py."""

import random


def order(essences, spec):
    return {"essences": essences, "spec": spec}


def random_essences(rng, spec, count):
    # Most notes are weaker than in the spec, and some are equal or too strong.
    return [
        [
            min(100, max(0, wanted + rng.choice([-9, -5, -2, -1, 0, 0, 0, 1])))
            for wanted in spec
        ]
        for _ in range(count)
    ]


def generate(seed):
    rng = random.Random(seed)
    samples = [
        order([[2, 5, 1], [4, 1, 3], [4, 6, 2]], [4, 5, 3]),
        order([[2, 5, 1], [4, 1, 9]], [4, 5, 3]),
    ]
    small = [
        order([], [1]),
        order([], [3, 2]),
        order([[3]], [3]),
        order([[4]], [3]),
        order([[0]], [3]),
        order([[3, 2]], [3, 2]),
        order([[3, 0], [0, 2]], [3, 2]),
        # Each note is right in one of them, but always next to one that is too strong.
        order([[3, 4], [5, 2]], [3, 2]),
        order([[1, 1], [2, 1], [1, 1]], [3, 2]),
        # Adding up the strengths would reach the spec.
        order([[1, 2], [2, 0]], [3, 2]),
        # Two notes with the same strength in the spec, and only one is reached.
        order([[4, 1]], [4, 4]),
        order([[5, 5, 5], [5, 5, 6], [0, 5, 5]], [5, 5, 5]),
    ]
    for _ in range(16):
        spec = [rng.randint(1, 12) for _ in range(rng.randint(2, 5))]
        small.append(order(random_essences(rng, spec, rng.randint(2, 7)), spec))
    spec = [rng.randint(10, 90) for _ in range(8)]
    large = [order(random_essences(rng, spec, 2_000), spec)]
    # One note can't be reached.
    weaker = [[*essence[:5], 4, *essence[6:]] for essence in large[0]["essences"]]
    large.append(order(weaker, spec))
    return {"samples": samples, "small": small, "large": large}
