"""Inputs only: the expected values come from solution.py."""

import random


def pairs(people):
    return [[a, b] for i, a in enumerate(people) for b in people[i + 1 :]]


def row(people, apart):
    return {"people": people, "apart": apart}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        row(["bo", "al", "cy"], [["al", "bo"]]),
        row(["bo", "al"], [["bo", "al"]]),
    ]
    small = [
        row(["al"], []),
        row(["bo", "al"], []),
        row(["cy", "al", "bo"], []),
        row(["cy", "al", "bo"], [["al", "bo"], ["bo", "al"], ["al", "bo"]]),
        row(["cy", "al", "bo"], [["al", "bo"], ["bo", "cy"]]),
        row(["al", "bo", "cy", "di"], [["di", "al"], ["bo", "cy"]]),
        # Somebody who can't sit next to anyone.
        row(["al", "bo", "cy", "di"], [["al", "bo"], ["cy", "al"], ["al", "di"]]),
    ]
    names = ["ali", "ben", "cem", "dora", "eve", "finn", "gus", "hana", "ida", "jon"]
    for _ in range(12):
        people = rng.sample(names, k=rng.randint(3, 6))
        options = pairs(people)
        small.append(row(people, rng.sample(options, k=rng.randint(1, len(options) - 1))))
    # Everybody can sit next to a few others, so most rows fail early.
    people = rng.sample(names, k=10)
    allowed = {frozenset((i, (i + step) % 10)) for i in range(10) for step in (1, 2)}
    apart = [
        [people[i], people[j]]
        for i in range(10)
        for j in range(i)
        if frozenset((i, j)) not in allowed
    ]
    rng.shuffle(apart)
    return {"samples": samples, "small": small, "large": [row(people, apart)]}
