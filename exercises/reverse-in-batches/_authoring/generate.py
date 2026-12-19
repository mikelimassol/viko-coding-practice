"""Inputs only: the expected values come from solution.py."""

import random


def train(wagons, size):
    return {"wagons": {"$list": wagons}, "size": size}


def generate(seed):
    rng = random.Random(seed)
    samples = [train([1, 2, 3, 4, 5, 6, 7], 3), train([5, 6, 7, 8], 2)]
    small = [
        train([], 1),
        train([], 4),
        train([5], 1),
        train([5], 2),
        train([5, 6], 2),
        train([5, 6], 3),
        train([1, 2, 3, 4, 5], 1),
        train([1, 2, 3, 4, 5], 2),
        train([1, 2, 3, 4, 5], 4),
        train([1, 2, 3, 4, 5], 5),
        train([1, 2, 3, 4, 5], 20_000),
        train([1, 2, 3, 4, 5, 6, 7, 8], 3),
    ]
    for _ in range(12):
        wagons = [rng.randint(1, 30) for _ in range(rng.randint(5, 14))]
        small.append(train(wagons, rng.randint(2, 5)))
    wagons = [rng.randint(1, 1_000_000) for _ in range(20_000)]
    large = [train(wagons, 3), train(wagons, 9_000)]
    return {"samples": samples, "small": small, "large": large}
