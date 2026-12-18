"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)

    def sea(rows, columns, land):
        return [
            "".join("#" if rng.random() < land else "." for _ in range(columns))
            for _ in range(rows)
        ]

    samples = [{"grid": ["##..", "#..#", "...#"]}, {"grid": ["#.", ".#"]}]
    small = [
        {"grid": ["."]},
        {"grid": ["#"]},
        {"grid": ["....", "...."]},
        {"grid": ["###", "###"]},
        {"grid": ["#.#.#"]},
        {"grid": ["#", ".", "#", "#"]},
        {"grid": ["#####", "#...#", "#.#.#", "#...#", "#####"]},
    ]
    small += [
        {"grid": sea(rng.randint(2, 7), rng.randint(2, 7), rng.choice([0.3, 0.5, 0.7]))}
        for _ in range(14)
    ]
    # One winding island down the left half, and many small ones on the right.
    full, left, right = "#" * 150, "#" + "." * 149, "." * 149 + "#"
    strip = [full, right, full, left] * 75
    large = [{"grid": [a + "." + b for a, b in zip(strip, sea(300, 149, 0.4))]}]
    return {"samples": samples, "small": small, "large": large}
