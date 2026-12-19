"""Inputs only: the expected values come from solution.py."""

import random


LETTERS = "abcdefghijklmnopqrstuvwxyz"


def random_name(rng, length):
    return "".join(rng.choices(LETTERS, k=length))


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"log": ["ida", "bo", "ida", "cy", "dot", "dot"]},
        {"log": ["ida", "bo", "cy", "ida"]},
    ]
    small = [
        [],
        ["ida"],
        ["ida", "ida"],
        ["ida", "bo"],
        ["ida", "bo", "ida", "bo"],
        ["ida", "bo", "bo", "ida", "cy"],
        # The second customer makes the part longer than the first one does.
        ["ida", "bo", "ida", "cy", "bo", "dot", "cy", "eve"],
        ["ida", "bo", "cy", "dot", "dot", "cy", "bo"],
        ["a", "ab", "a", "b", "ab", "b", "c"],
    ]
    for _ in range(16):
        # Later deliveries go to other customers, so that there are several parts.
        size = rng.randint(6, 18)
        log = [LETTERS[(i + rng.randint(0, 5)) // 3] for i in range(size)]
        small.append(log)
    # Nearly every customer gets one delivery.
    single = [random_name(rng, 5) for _ in range(10_000)]
    # The last delivery goes to the first customer again, so nothing can be cut.
    whole = [*single[:-1], single[0]]
    # Groups of 100 deliveries to about 40 customers.
    grouped = []
    for _ in range(100):
        names = [random_name(rng, 5) for _ in range(40)]
        grouped += rng.choices(names, k=100)
    return {
        "samples": samples,
        "small": [{"log": log} for log in small],
        "large": [{"log": log} for log in (single, grouped, whole)],
    }
