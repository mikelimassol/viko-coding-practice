"""Inputs only: the expected values come from solution.py."""

import random


def empty(size):
    return {"hall": ["." * size] * size}


def with_statues(rng, size, share):
    rows = [
        "".join("#" if rng.random() < share else "." for _ in range(size))
        for _ in range(size)
    ]
    return {"hall": rows}


def generate(seed):
    rng = random.Random(seed)
    samples = [empty(4), {"hall": [".#..", "....", "....", "...."]}]
    small = [
        empty(1),
        {"hall": ["#"]},
        empty(2),
        empty(3),
        empty(5),
        empty(6),
        # Statues between guards don't block the view.
        {"hall": ["...", ".#.", "..."]},
        {"hall": ["....", ".##.", ".##.", "...."]},
        {"hall": [".....", "#####", ".....", ".....", "....."]},
    ]
    small += [with_statues(rng, rng.randint(4, 7), 0.15) for _ in range(12)]
    large = [empty(10), with_statues(rng, 10, 0.05)]
    return {"samples": samples, "small": small, "large": large}
