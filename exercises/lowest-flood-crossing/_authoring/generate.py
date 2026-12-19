"""Inputs only: the expected values come from solution.py."""

import random


def land(rng, rows, columns, deepest):
    return [[rng.randint(0, deepest) for _ in range(columns)] for _ in range(rows)]


def winding(rng, size):
    # Deep ditches with one way through each, at the top and at the bottom in turn.
    depths = land(rng, size, size, 4_000)
    for column in range(3, size - 1, 4):
        gap = 0 if column % 8 == 3 else size - 1
        for row in range(size):
            if row != gap:
                depths[row][column] = rng.randint(6_000, 10_000)
    return depths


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
    samples = [
        [[5, 9, 1], [2, 8, 7], [3, 3, 9]],
        [[1, 9, 1, 1, 1], [1, 9, 1, 9, 1], [1, 2, 1, 9, 1]],
    ]
    small = [
        [[4]],
        [[4], [2], [3]],
        [[0, 0]],
        [[3, 1, 2]],
        [[7, 7, 7], [7, 7, 7]],
        # The first column is the deepest part.
        [[9, 1, 1], [8, 1, 1]],
        [[1, 1, 9], [1, 1, 8]],
        # The shallow way round is of no use, because the last square is deep anyway.
        [[1, 5, 5, 1, 9], [1, 1, 5, 1, 9], [9, 1, 1, 1, 9]],
        # The safest crossing goes back to the left for a while.
        [
            [1, 1, 1, 1, 9, 9],
            [9, 9, 9, 1, 9, 9],
            [9, 1, 1, 1, 9, 9],
            [9, 1, 9, 9, 9, 9],
            [9, 1, 1, 1, 1, 1],
        ],
        [[2, 1, 1, 1, 2], [2, 3, 3, 3, 2], [2, 2, 2, 2, 3]],
    ]
    for _ in range(16):
        deepest = rng.choice([3, 6, 30])
        small.append(land(rng, rng.randint(2, 6), rng.randint(3, 6), deepest))
    large = [
        land(rng, 100, 100, 10_000),
        winding(rng, 100),
        # Every square is a little deeper than the one before, except for the last.
        corridor(
            rng,
            100,
            (7_000, 10_000),
            lambda number, count: 1_000 + number if number < count - 1 else 1_000,
        ),
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"depths": depths} for depths in group] for name, group in groups.items()
    }
