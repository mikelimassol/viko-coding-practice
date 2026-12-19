"""Inputs only: the expected values come from solution.py."""

import random


def string(beads, shortest):
    return {"beads": beads, "shortest": shortest}


def generate(seed):
    rng = random.Random(seed)
    samples = [string("rrgrr", 1), string("rrgrr", 2)]
    small = [
        string("r", 1),
        string("r", 2),
        string("rg", 1),
        string("rg", 2),
        string("rrrr", 1),
        string("rrrr", 2),
        string("rrrr", 3),
        string("rgb", 1),
        # The first pieces fit, but the last one is too short.
        string("rrrrg", 2),
        string("rggrbb", 2),
        string("rgrgrgr", 3),
        string("abbaabba", 1),
    ]
    for _ in range(12):
        beads = "".join(rng.choices("rg", k=rng.randint(5, 9)))
        small.append(string(beads, rng.randint(1, 3)))
    large = [
        string("r" * 24, 4),
        string("rrrrrgrrrrrrrgrrrrrrrrrr", 3),
        # Any piece is long enough here, but few of them look the same from both sides.
        string("rgbgrbrgbbgrgbrgrbgbrgbr", 1),
    ]
    return {"samples": samples, "small": small, "large": large}
