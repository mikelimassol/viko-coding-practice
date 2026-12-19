"""Inputs only: the expected values come from solution.py."""

import random


def chain(bulbs, spares):
    return {"bulbs": bulbs, "spares": spares}


def random_bulbs(rng, colours, count):
    return "".join(rng.choices(colours, k=count))


def generate(seed):
    rng = random.Random(seed)
    samples = [chain("rgrrbggg", 1), chain("rgb", 0)]
    small = [
        chain("r", 0),
        chain("r", 5),
        chain("rrrr", 0),
        chain("rrrr", 2),
        chain("rgby", 10),
        chain("rgby", 3),
        chain("rgby", 2),
        chain("rrggg", 0),
        # The longest stretch ends at the last bulb.
        chain("ggrbrrrr", 1),
        # The most common colour of the whole chain is not the best one.
        chain("rgrgrgrbbbb", 0),
        chain("rrrgbbrrrgggg", 2),
        chain("aaaabbbbbcccccc", 1),
    ]
    for _ in range(14):
        bulbs = random_bulbs(rng, "rgb", rng.randint(6, 18))
        small.append(chain(bulbs, rng.randint(0, 4)))
    few = random_bulbs(rng, "rgby", 30_000)
    letters = "abcdefghijklmnopqrstuvwxyz"
    many = random_bulbs(rng, letters, 18_000) + random_bulbs(rng, "rgbyw", 12_000)
    large = [chain(few, 3_000), chain(many, 4_000)]
    return {"samples": samples, "small": small, "large": large}
