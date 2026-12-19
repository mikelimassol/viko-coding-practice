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


def charts(old, new):
    return {"old": {"$tree": old}, "new": {"$tree": new}}


def generate(seed):
    rng = random.Random(seed)
    samples = [charts([1, 2, 3, 4], [1, 2, 5, None, 4]), charts([7, 8], [])]
    small = [
        charts([], []),
        charts([], [1, 2, 3]),
        charts([1], [1]),
        charts([1], [2]),
        charts([1, 2], [1, None, 2]),
        charts([1, 2, 3], [1, 3, 2]),
        charts([1, 2, 3], [1, 2, 3]),
        # The bosses are different, but everybody below them is the same.
        charts([1, 2, 3, 4, 5], [9, 2, 3, 4, 5]),
        charts([1, 2, 3, 4, 5, 6, 7], [1, 2]),
        charts([1, None, 2, None, 3], [1, 2, None, 3]),
        charts([5, 5, 5], [5, 5, None, 5]),
        # Somebody has left, and the people on the other side are still the same.
        charts([1, 2, 3, None, None, 4], [1, None, 3, 4]),
        charts([1, 2, 3, 4, 5, 6, 7], [1, None, 3, 6, 7]),
        charts(
            [1, 2, 3, 4, None, None, 5, 6, None, None, 7],
            [1, 2, 3, None, None, None, 5, None, 7],
        ),
    ]
    for _ in range(8):
        old, new = (
            tree(places, [rng.randint(1, 3) for _ in places])
            for places in (
                tree_places(rng, rng.randint(2, 5), rng.randint(2, 4)) for _ in range(2)
            )
        )
        small.append({"old": old, "new": new})
    for _ in range(6):
        places = tree_places(rng, rng.randint(3, 5), 5)
        people = [rng.randint(1, 99) for _ in places]
        moved = [100 if rng.random() < 0.2 else person for person in people]
        small.append({"old": tree(places, people), "new": tree(places, moved)})
    places = long_way_down(rng)
    people = [rng.randint(1, 1_000_000) for _ in places]
    moved = [1 if rng.random() < 0.1 else person for person in people]
    large = [{"old": tree(places, people), "new": tree(places, moved)}]
    return {"samples": samples, "small": small, "large": large}
