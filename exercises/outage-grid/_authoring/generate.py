"""Inputs only: the expected values come from solution.py."""

import random


def centre(rng, rows, columns, weights):
    return ["".join(rng.choices(".x#", weights, k=columns)) for _ in range(rows)]


def generate(seed):
    rng = random.Random(seed)
    samples = [["..#..", "x.#..", "....."], ["x.", ".."]]
    small = [
        ["."],
        ["x"],
        ["#"],
        ["..."],
        ["..x.#.."],
        [".", "#", "x", "."],
        ["#x#", "...", "#.#"],
        [".#.", "#x#", ".#."],
        # Two of them, and everything in their rows and columns.
        ["x...", "....", "....", "...x"],
        ["x.#.x", "..#..", "#####", "....x"],
        ["....", "....", "...."],
        ["xx", "xx"],
        # The wall stops one side, but the other way round is open.
        ["x#.", "...", ".#x"],
    ]
    for _ in range(14):
        rows, columns = rng.randint(2, 6), rng.randint(2, 7)
        small.append(centre(rng, rows, columns, [12, 2, 3]))
    sparse = [["."] * 250 for _ in range(250)]
    for row in range(0, 250, 2):
        for column in range(250):
            sparse[row][column] = "x"
        sparse[row][rng.randrange(250)] = "#"
    large = [["".join(line) for line in sparse], centre(rng, 250, 250, [500, 499, 1])]
    groups = {"samples": samples, "small": small, "large": large}
    return {name: [{"grid": grid} for grid in group] for name, group in groups.items()}
