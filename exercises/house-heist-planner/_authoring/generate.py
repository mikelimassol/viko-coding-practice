"""Inputs only: the expected values come from solution.py."""

import random


def street(amounts, circle):
    return {"amounts": amounts, "circle": circle}


def generate(seed):
    rng = random.Random(seed)
    samples = [street([6, 1, 2, 9, 4], False), street([6, 1, 2, 4, 9], True)]
    small = []
    for amounts in (
        [],
        [7],
        [0],
        [3, 8],
        [8, 3],
        [5, 1, 5],
        [9, 1, 1, 9],
        [2, 7, 9, 3, 1],
        [4, 4, 4, 4, 4],
        [9, 0, 0, 9, 0, 0, 9],
    ):
        small += [street(amounts, False), street(amounts, True)]
    for number in range(12):
        amounts = [rng.randint(0, 20) for _ in range(rng.randint(4, 11))]
        small.append(street(amounts, number % 2 == 0))
    large = [
        street([rng.randint(0, 1_000) for _ in range(300)], circle)
        for circle in (False, True)
    ]
    return {"samples": samples, "small": small, "large": large}
