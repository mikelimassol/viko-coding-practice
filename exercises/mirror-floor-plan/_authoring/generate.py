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


def plan(halls, kept):
    return {"entrance": {"$tree": halls}, "kept": kept}


def generate(seed):
    rng = random.Random(seed)
    samples = [plan([1, 2, 3, 4, 5], []), plan([1, 2, 3, 4, 5], [1, 5])]
    small = [
        plan([], []),
        plan([], [1]),
        plan([1], []),
        plan([1, 2], []),
        plan([1, None, 2], []),
        plan([1, 2], [1]),
        plan([1, 2], [9, 2]),
        plan([1, 2, 3, 4, 5, 6, 7], []),
        plan([1, 2, 3, 4, 5, 6, 7], [3]),
        plan([1, 2, 3, 4, 5, 6, 7], [7, 3, 2, 1]),
        plan([1, 2, None, 3, None, 4], [2]),
    ]
    for _ in range(12):
        places = tree_places(rng, rng.randint(3, 6), rng.randint(2, 5))
        halls = rng.sample(range(1, 60), k=sum(places))
        kept = rng.sample(range(1, 60), k=rng.randint(0, 25))
        small.append({"entrance": tree(places, halls), "kept": kept})
    places = long_way_down(rng)
    halls = rng.sample(range(1, 1_000_001), k=sum(places))
    # About a quarter of the halls, and some numbers that aren't in the plan.
    others = rng.sample(sorted(set(range(1, 1_000_001)) - set(halls)), k=5_000)
    kept = rng.sample(halls, k=4_000) + others
    rng.shuffle(kept)
    large = [{"entrance": tree(places, halls), "kept": kept}]
    return {"samples": samples, "small": small, "large": large}
