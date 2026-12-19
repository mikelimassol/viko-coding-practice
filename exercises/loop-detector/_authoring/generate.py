"""Inputs only: the expected values come from solution.py."""

import random


def route(stops, cycle_at=None):
    data = {"$list": stops}
    if cycle_at is not None:
        data["$cycleAt"] = cycle_at
    return {"route": data}


def generate(seed):
    rng = random.Random(seed)
    samples = [route([4, 8, 4, 9], 1), route([3, 3])]
    small = [
        route([]),
        route([1]),
        route([1], 0),
        route([1, 2], 0),
        route([1, 2], 1),
        route([1, 2, 3], 2),
        route([1, 2, 3], 0),
        route([5, 5, 5, 5]),
        route([5, 5, 5, 5], 2),
        route([1, 2, 1, 2, 1, 2]),
    ]
    for _ in range(12):
        stops = [rng.randint(1, 5) for _ in range(rng.randint(3, 12))]
        has_loop = rng.random() < 0.8
        small.append(route(stops, rng.randrange(len(stops)) if has_loop else None))
    stops = [rng.randint(1, 1_000_000) for _ in range(20_000)]
    large = [route(stops, 9_000), route(stops)]
    return {"samples": samples, "small": small, "large": large}
