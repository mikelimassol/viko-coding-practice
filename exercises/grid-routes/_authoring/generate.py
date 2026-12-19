"""Inputs only: the expected values come from solution.py."""

import random


def open_city(rows, columns):
    return {"city": ["." * columns] * rows}


def city(rng, rows, columns, closed):
    lines = [
        ["#" if rng.random() < closed else "." for _ in range(columns)]
        for _ in range(rows)
    ]
    lines[-1][0] = lines[0][-1] = "."
    return {"city": ["".join(line) for line in lines]}


def generate(seed):
    rng = random.Random(seed)
    samples = [{"city": ["...", ".#.", "..."]}, {"city": ["..", "..", "#."]}]
    small = [
        open_city(1, 1),
        {"city": ["#"]},
        open_city(1, 5),
        open_city(5, 1),
        open_city(4, 6),
        {"city": [".#", ".."]},
        {"city": [".#."]},
        {"city": ["....", "####", "...."]},
        # Open the other way round, from the top left to the bottom right.
        {"city": ["..#", "#..", "##."]},
        {"city": ["#..", "...", "..#"]},
    ]
    for _ in range(14):
        small.append(city(rng, rng.randint(2, 7), rng.randint(2, 7), 0.15))
    large = [open_city(100, 100), city(rng, 90, 100, 0.08)]
    return {"samples": samples, "small": small, "large": large}
