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


def network(values):
    return {"centre": {"$tree": values}}


def generate(seed):
    rng = random.Random(seed)
    samples = [network([4, 9, -2, None, 5, 8, 3]), network([-3, 10, -4])]
    small = [
        network([]),
        network([5]),
        network([-5]),
        network([0, 0]),
        network([-5, -2]),
        network([-1_000, -1_000]),
        network([-5, -2, -3]),
        network([-5, None, 9]),
        network([1, 2, 3]),
        network([-100, 5, 6, 7, 8, None, 9]),
        network([2, -1, None, -1, None, 9]),
        network([2, -5, None, -5, None, 9]),
        network([10, -20, -20, 30, 30, 30, 30]),
    ]
    for _ in range(16):
        places = tree_places(rng, rng.randint(2, 6), rng.randint(1, 4))
        values = [rng.randint(-9, 7) for _ in places]
        small.append({"centre": tree(places, values)})
    places = tree_places(rng, 400, 50)
    large = [{"centre": tree(places, [rng.randint(-1_000, 900) for _ in places])}]
    return {"samples": samples, "small": small, "large": large}
