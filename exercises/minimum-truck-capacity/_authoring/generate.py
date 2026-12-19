"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"weights": [1, 1, 1, 1, 8, 2], "trips": 2, "slots": 3},
        {"weights": [5, 5, 5], "trips": 1, "slots": 2},
    ]
    small = [
        {"weights": [4], "trips": 1, "slots": 1},
        {"weights": [4, 6], "trips": 5, "slots": 5},
        {"weights": [4, 6, 1], "trips": 3, "slots": 1},
        {"weights": [4, 6, 1, 1], "trips": 3, "slots": 1},
        {"weights": [2, 3, 4], "trips": 1, "slots": 3},
        {"weights": [9, 1, 1, 1], "trips": 2, "slots": 4},
        {"weights": [1, 9, 1, 9], "trips": 2, "slots": 2},
        {"weights": [7, 7, 7, 7, 7, 7], "trips": 3, "slots": 2},
        {"weights": [10_000, 10_000], "trips": 1, "slots": 10_000},
    ]
    for _ in range(14):
        count = rng.randint(4, 12)
        weights = [rng.randint(1, 12) for _ in range(count)]
        trips = rng.randint(2, 5)
        slots = rng.randint(max(1, count // trips), count)
        small.append({"weights": weights, "trips": trips, "slots": slots})
    # Light parcels first, and hardly any room to spare: the slots decide.
    for _ in range(6):
        trips = rng.randint(2, 4)
        slots = rng.randint(2, 4)
        count = trips * slots - rng.randint(0, 1)
        weights = sorted(rng.randint(1, 12) for _ in range(count))
        small.append({"weights": weights, "trips": trips, "slots": slots})
    weights = [rng.randint(1, 10_000) for _ in range(10_000)]
    large = [
        {"weights": weights, "trips": 40, "slots": 300},
        # One parcel short of too many.
        {"weights": weights[:9_999], "trips": 100, "slots": 100},
    ]
    return {"samples": samples, "small": small, "large": large}
