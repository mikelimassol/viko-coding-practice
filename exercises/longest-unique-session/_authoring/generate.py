"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"pages": ["/home", "/cart", "/home", "/help", "/cart", "/cart"]},
        {"pages": ["/home", "/home", "/home"]},
    ]
    small = [
        {"pages": []},
        {"pages": ["/home"]},
        {"pages": ["/a", "/b", "/c", "/d"]},
        {"pages": ["/a", "/b", "/b", "/a"]},
        {"pages": ["/a", "/b", "/a", "/c", "/b", "/d"]},
        {"pages": ["/a", "/A", "/a/", "/a"]},
    ]
    for _ in range(14):
        names = [f"/{letter}" for letter in "abcdefg"[: rng.randint(2, 7)]]
        small.append({"pages": rng.choices(names, k=rng.randint(3, 16))})
    # Each block has every page once, so runs without a repeat are very long.
    names = [f"/p{number}" for number in range(2_500)]
    large = [{"pages": [p for _ in range(6) for p in rng.sample(names, k=len(names))]}]
    return {"samples": samples, "small": small, "large": large}
