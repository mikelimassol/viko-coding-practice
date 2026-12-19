"""Inputs only: the expected values come from solution.py."""

import random


def van(portions, most):
    return {"portions": portions, "most": most}


def shuffled(rng, counts):
    portions = [name for name, count in counts.items() for _ in range(count)]
    rng.shuffle(portions)
    return portions


def generate(seed):
    rng = random.Random(seed)
    samples = [van(["nuts", "figs", "nuts"], 2), van(["figs", "nuts"], 5)]
    small = [
        van([], 3),
        van(["figs"], 1),
        van(["figs", "figs"], 1),
        van(["figs", "figs", "figs"], 3),
        van(["kiwi", "figs", "nuts"], 3),
        van(["nuts", "figs", "nuts", "figs"], 4),
        van(["nuts", "figs", "nuts", "figs"], 3),
        # One name is the beginning of another one.
        van(["figs", "fig", "figs", "fig"], 2),
        van(["b", "a", "b", "c", "b"], 4),
    ]
    names = ["cocoa", "figs", "honey", "kiwi", "nuts"]
    for _ in range(10):
        portions = [rng.choice(names) for _ in range(rng.randint(4, 7))]
        small.append(van(portions, rng.randint(2, 6)))
    large = [
        van(shuffled(rng, {"figs": 8, "kiwi": 7, "nuts": 7}), 22),
        van(shuffled(rng, {"figs": 10, "kiwi": 2, "nuts": 8, "mint": 2}), 12),
    ]
    return {"samples": samples, "small": small, "large": large}
