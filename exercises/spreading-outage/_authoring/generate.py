"""Inputs only: the expected values come from solution.py."""

import random


def stations(rng, rows, columns, weights):
    return {
        "grid": ["".join(rng.choices(".ox", weights, k=columns)) for _ in range(rows)]
    }


def winding(size):
    # One long line of stations that winds from side to side, and fails at one end.
    rows = []
    for row in range(size):
        if row % 2 == 0:
            rows.append("o" * size)
        elif row % 4 == 1:
            rows.append("." * (size - 1) + "o")
        else:
            rows.append("o" + "." * (size - 1))
    rows[0] = "x" + rows[0][1:]
    return {"grid": rows}


def generate(seed):
    rng = random.Random(seed)
    samples = [{"grid": ["xoo", ".o.", "o.o"]}, {"grid": ["xoox"]}]
    small = [
        {"grid": ["."]},
        {"grid": ["o"]},
        {"grid": ["x"]},
        {"grid": ["ox"]},
        {"grid": ["oo", "oo"]},
        {"grid": ["xx", "xx"]},
        {"grid": ["x.", ".o"]},
        {"grid": ["o", "o", "x", "o", "o", "o"]},
        {"grid": ["ooooo", "ooooo", "ooxoo", "ooooo", "ooooo"]},
        {"grid": ["x.ooo", "o.o.o", "ooo.o"]},
        {"grid": ["xooooooo", "........", "ooooooox"]},
        winding(7),
    ]
    for _ in range(10):
        small.append(stations(rng, rng.randint(2, 7), rng.randint(2, 7), [4, 8, 1]))
    # Many failed stations at once, which is quick for any way of counting minutes.
    small.append(stations(rng, 100, 100, [10, 60, 30]))
    large = [winding(99)]
    return {"samples": samples, "small": small, "large": large}
