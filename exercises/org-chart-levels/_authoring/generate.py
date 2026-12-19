"""Inputs only: the expected values come from solution.py."""

import random


def tree_places(rng, levels, width):
    # Which places hold a node, level by level, with at most width on each.
    places = [True]
    nodes = 1
    for _ in range(levels - 1):
        filled = set(rng.sample(range(2 * nodes), k=min(width, 2 * nodes)))
        places += [place in filled for place in range(2 * nodes)]
        nodes = len(filled)
    return places


def tree(places, values):
    values = iter(values)
    filled = [next(values) if place else None for place in places]
    while filled and filled[-1] is None:
        filled.pop()
    return {"$tree": filled}


def chart(values):
    return {"boss": {"$tree": values}}


def generate(seed):
    rng = random.Random(seed)
    samples = [chart([10, 20, 0, None, 40, 50]), chart([7, 0, None, 9])]
    small = [
        chart([]),
        chart([5]),
        chart([0]),
        chart([0, 0, 0]),
        chart([1, 2, 3, 4, 5, 6, 7]),
        chart([1, 2, None, 3, None, 4]),
        chart([1, None, 2, None, 3, None, 4]),
        chart([0, 1, 2]),
        chart([1, 0, 0, None, 4, 5]),
    ]
    for _ in range(12):
        places = tree_places(rng, rng.randint(2, 5), rng.randint(1, 5))
        values = [rng.choice([0, *range(1, 9)]) for _ in places]
        small.append({"boss": tree(places, values)})
    # Hundreds of levels, with about fifty people on each.
    places = tree_places(rng, 400, 50)
    large = [{"boss": tree(places, [rng.randint(0, 1_000_000) for _ in places])}]
    return {"samples": samples, "small": small, "large": large}
