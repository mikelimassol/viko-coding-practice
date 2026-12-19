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


def long_way_down(rng):
    # One long line of nodes, with a full tree of 14 levels below the last one.
    places = [True]
    for _ in range(386):
        places += rng.choice([[True, False], [False, True]])
    for level in range(1, 14):
        places += [True] * 2**level
    return places


def chart(values):
    return {"boss": {"$tree": values}}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        chart([1, 2, 3, 4, 5, None, None, 6]),
        chart([1, 2, None, 3, 4, 5, None, None, 6]),
    ]
    small = [
        chart([]),
        chart([1]),
        chart([1, 2]),
        chart([1, None, 2]),
        chart([1, 2, 3]),
        chart([1, 2, None, 3, None, 4]),
        chart([1, 2, 3, 4, 5, 6, 7]),
        chart([1, 2, 3, None, None, 4, 5, 6, None, None, 7, 8, None, None, 9]),
    ]
    for _ in range(14):
        places = tree_places(rng, rng.randint(3, 8), rng.randint(1, 4))
        values = [rng.randint(1, 99) for _ in places]
        small.append({"boss": tree(places, values)})
    places = long_way_down(rng)
    large = [{"boss": tree(places, [rng.randint(1, 1_000_000) for _ in places])}]
    return {"samples": samples, "small": small, "large": large}
