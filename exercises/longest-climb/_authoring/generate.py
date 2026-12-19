"""Inputs only: the expected values come from solution.py."""

import random


def tour(heights, reach):
    return {"heights": heights, "reach": reach}


def mountain(rng, rows, columns, highest):
    return [[rng.randint(0, highest) for _ in range(columns)] for _ in range(rows)]


def slope(rng, size):
    # Up towards the bottom right, with a few holes and cliffs.
    heights = [[2 * (row + column) for column in range(size)] for row in range(size)]
    for _ in range(size):
        row, column = rng.randrange(size), rng.randrange(size)
        heights[row][column] = rng.randint(0, 400)
    return heights


def generate(seed):
    rng = random.Random(seed)
    samples = [
        tour([[1, 2, 9], [4, 3, 8], [5, 6, 7]], 2),
        tour([[1, 5, 6], [2, 4, 7]], 1),
    ]
    small = [
        tour([[3]], 1),
        tour([[5, 5], [5, 5]], 3),
        tour([[1, 2, 3, 4]], 1),
        tour([[4, 3, 2, 1]], 1),
        tour([[0, 10, 20]], 9),
        tour([[0, 10, 20]], 10),
        # The short way up is steep, and the long one isn't.
        tour([[1, 9, 10], [2, 8, 7], [3, 4, 6]], 2),
        tour([[1, 9, 10], [2, 8, 7], [3, 4, 6]], 8),
        # Level ground doesn't count as up.
        tour([[1, 2, 2, 3], [0, 1, 2, 3]], 1),
        tour([[7], [8], [9], [1], [2]], 5),
    ]
    for _ in range(16):
        heights = mountain(
            rng, rng.randint(2, 5), rng.randint(2, 5), rng.choice([5, 12])
        )
        small.append(tour(heights, rng.randint(1, 5)))
    large = [tour(slope(rng, 100), 2), tour(slope(rng, 100), 150)]
    return {"samples": samples, "small": small, "large": large}
