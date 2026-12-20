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


def long_way_down(rng, left):
    # One long line of nodes, with 13 full levels below the last one.
    places = [True]
    for _ in range(386):
        goes_left = rng.random() < left
        places += [goes_left, not goes_left]
    for level in range(1, 14):
        places += [True] * 2**level
    return places


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"$tree": [1, 2, 3, 4, 5, 6, 7]},
        {"$tree": [1, 2, 3, None, 4, None, None, None, 5, None, 6]},
    ]
    small = [
        {"$tree": []},
        {"$tree": [1]},
        {"$tree": [1, 2]},
        {"$tree": [1, None, 2]},
        {"$tree": [1, 2, None, 3, None, 4]},
        {"$tree": [1, 2, None, None, 3, 4, None, None, 5]},
        {"$tree": [5, 5, 5, 5, 5, 5, 5]},
        # The left one has the higher number, and then both ways cross the middle.
        {"$tree": [1, 2, 3, None, 9, 4]},
        {"$tree": [1, 2, 3, None, 4, 5, None, None, 6, 7, None, None, 8, 9]},
        {"$tree": [9, 8, 7, 6, 5, 4, 3, 2, 1, 2, 3, 4, 5, 6, 7]},
    ]
    for _ in range(14):
        places = tree_places(rng, rng.randint(3, 7), rng.randint(2, 5))
        small.append(tree(places, rng.sample(range(1, 100), k=sum(places))))
    large = []
    for left in (0.97, 0.1):
        places = long_way_down(rng, left)
        numbers = rng.sample(range(1, 1_000_001), k=sum(places))
        large.append(tree(places, numbers))
    groups = {"samples": samples, "small": small, "large": large}
    return {name: [{"top": top} for top in group] for name, group in groups.items()}
