"""Inputs only: the expected values come from solution.py."""

import random


def random_roof(rng, rows, columns, free):
    return [
        "".join("." if rng.random() < free else "#" for _ in range(columns))
        for _ in range(rows)
    ]


def generate(seed):
    rng = random.Random(seed)
    samples = [["#.#..", ".....", "...#."], ["##", "##"]]
    small = [
        ["."],
        ["#"],
        ["...."],
        [".", ".", "."],
        ["#."],
        ["#", "."],
        ["...", "...", "..."],
        ["...", ".#.", "..."],
        ["....", "....", "...."],
        # The same size twice: further to the right, but in a higher row.
        ["#..", "...", "..#"],
        ["###..", "..#..", "..###"],
        ["..#..", "..#.."],
        # Three free areas side by side, but the corner between them is taken.
        ["#..", "...", "..."],
        ["...#", "...#", "...#", "####"],
        ["####", "#...", "#...", "#..."],
    ]
    small += [
        random_roof(rng, rng.randint(2, 7), rng.randint(2, 7), free)
        for free in (0.5, 0.7, 0.8, 0.85, 0.9) * 3
    ]
    large = [
        random_roof(rng, 250, 250, 0.9995),
        random_roof(rng, 250, 250, 0.9992),
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {name: [{"roof": roof} for roof in group] for name, group in groups.items()}
