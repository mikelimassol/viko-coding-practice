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


def chart(values, first, second):
    return {"boss": {"$tree": values}, "first": first, "second": second}


def generate(seed):
    rng = random.Random(seed)
    samples = [chart([1, 2, 3, 4, 5], 4, 5), chart([1, 2, 3, 4, 5], 2, 5)]
    small = [
        chart([1], 1, 1),
        chart([1, 2], 1, 2),
        chart([1, 2], 2, 2),
        chart([1, 2, 3], 2, 3),
        chart([1, 2, 3], 2, 9),
        chart([1, 2, 3], 8, 9),
        chart([1, 2, 3], 9, 9),
        chart([6, 5, None, 4, None, 3, None, 2], 2, 3),
        chart([6, 5, None, 4, None, 3, None, 2], 2, 5),
        chart([1, 2, 3, 4, 5, 6, 7], 4, 7),
        chart([1, 2, 3, 4, 5, 6, 7], 7, 6),
    ]
    for _ in range(14):
        places = tree_places(rng, rng.randint(3, 5), rng.randint(2, 5))
        values = rng.sample(range(1, 60), k=sum(places))
        first, second = rng.choices(values, k=2)
        small.append(
            {"boss": tree(places, values), "first": first, "second": second}
        )
    # Two people at the very bottom, who work for the last person above them.
    places = long_way_down(rng)
    values = rng.sample(range(1, 1_000_001), k=sum(places))
    first, second = values[-2:]
    large = [{"boss": tree(places, values), "first": first, "second": second}]
    return {"samples": samples, "small": small, "large": large}
