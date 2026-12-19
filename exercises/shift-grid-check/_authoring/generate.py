"""Inputs only: the expected values come from solution.py."""

import random


def plan(grid, height, width):
    return {"grid": grid, "height": height, "width": width}


def random_grid(rng, wards, hours, names):
    return [[rng.choice(names) for _ in range(hours)] for _ in range(wards)]


def generate(seed):
    rng = random.Random(seed)
    fine = [
        ["ana", "ben", "", "cleo"],
        ["cleo", "", "ana", "ben"],
        ["ben", "ana", "cleo", ""],
        ["", "cleo", "ben", "ana"],
    ]
    clashing = [
        ["ana", "", "ben", ""],
        ["", "ana", "", "dev"],
        ["cleo", "", "", "dev"],
        ["", "ben", "", "ben"],
    ]
    samples = [plan(fine, 2, 2), plan(clashing, 2, 2)]
    small = [
        plan([[""]], 1, 1),
        plan([["ana"]], 1, 1),
        plan([["", ""], ["", ""]], 2, 2),
        plan([["ana", "ana"]], 1, 1),
        plan([["ana"], ["ana"]], 1, 1),
        plan([["ana", "ben"], ["ben", "ana"]], 1, 1),
        plan([["ana", "ben"], ["ben", "ana"]], 1, 2),
        plan([["ana", "ben"], ["ben", "ana"]], 2, 2),
        # Next to each other, but in different zones.
        plan([["", "ana", "", ""], ["", "", "ana", ""]], 2, 2),
        # Only the zones of 2 wards by 3 hours find this one.
        plan([["zoe", "", "", "", "", ""], ["", "", "zoe", "", "", ""]], 2, 3),
        plan([["zoe", "", ""], ["", "", ""], ["", "zoe", ""], ["", "", ""]], 2, 3),
        plan([["zoe", "", ""], ["", "", ""], ["", "zoe", ""], ["", "", ""]], 4, 3),
        plan([["zoe", "amy", "zoe", "amy", "zoe"]], 1, 5),
    ]
    names = ["", "", "", "ana", "ben", "cleo", "dev", "eli", "fay", "gus", "hal"]
    for _ in range(12):
        height, width = rng.randint(1, 3), rng.randint(1, 3)
        wards, hours = height * rng.randint(1, 2), width * rng.randint(1, 3)
        small.append(plan(random_grid(rng, wards, hours, names), height, width))
    letters = "abcdefghijklmnopqrstuvwxyz"
    many = [a + b + c for a in letters for b in letters for c in letters]
    large = [plan(random_grid(rng, 200, 200, many), 10, 20)]
    return {"samples": samples, "small": small, "large": large}
