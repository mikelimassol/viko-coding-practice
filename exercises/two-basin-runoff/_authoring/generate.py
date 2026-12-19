"""Inputs only: the expected values come from solution.py."""

import random


def valley(rng, rows, columns, highest):
    return [[rng.randint(0, highest) for _ in range(columns)] for _ in range(rows)]


def terraces(rng, size, hole):
    # A ridge in the middle with wide steps on both sides, and a large hole in it.
    middle = size // 2
    heights = [
        [900 - abs(column - middle) // 12 * 100 for column in range(size)]
        for _ in range(size)
    ]
    for row in range(8, size - 8):
        for column in range(middle - hole, middle + hole):
            heights[row][column] = 5
    for _ in range(size):
        row, column = rng.randrange(size), rng.randrange(size)
        heights[row][column] += rng.choice([-3, 50])
    return heights


def corridor(rng, size, walls, along):
    # One way through, which winds from side to side.
    grid = [[rng.randint(*walls) for _ in range(size)] for _ in range(size)]
    path = [(0, 0)]
    last = (size - 2) // 4 * 4
    for row in range(0, last + 1, 2):
        columns = range(1, size - 1) if row % 4 == 0 else range(size - 2, 0, -1)
        path += [(row, column) for column in columns]
        if row < last:
            path.append((row + 1, path[-1][1]))
    path.append((last, size - 1))
    for number, (row, column) in enumerate(path):
        grid[row][column] = along(number, len(path))
    return grid


def generate(seed):
    rng = random.Random(seed)
    samples = [[[3, 5, 4], [2, 6, 1], [4, 0, 5]], [[1, 1], [2, 1]]]
    small = [
        [[7]],
        [[1, 2]],
        [[3], [1], [2]],
        [[5, 1, 5]],
        [[1, 5, 1]],
        [[0, 0, 0], [0, 0, 0]],
        # Level ground in a hole, on a ridge and next to an edge.
        [[9, 9, 9, 9], [9, 2, 2, 9], [9, 9, 9, 9]],
        [[1, 7, 7, 1], [1, 7, 7, 1]],
        [[4, 4, 6, 3], [5, 4, 6, 3]],
        # The way to the river first goes right, and then back below.
        [[9, 5, 4, 9], [9, 9, 3, 9], [1, 2, 3, 9]],
        [[1, 2, 3, 4, 5], [10, 9, 8, 7, 6]],
    ]
    for _ in range(14):
        highest = rng.choice([2, 3, 9])
        small.append(valley(rng, rng.randint(2, 5), rng.randint(2, 6), highest))
    large = [
        terraces(rng, 120, 40),
        terraces(rng, 120, 10),
        # A long, level valley with one ridge across it.
        corridor(
            rng,
            120,
            (800, 1_000),
            lambda number, count: 700 if number == count - 300 else 400,
        ),
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"heights": heights} for heights in group]
        for name, group in groups.items()
    }
