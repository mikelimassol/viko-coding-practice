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


def in_order(places):
    # The number of each node, counted level by level, from left to right in the tree.
    numbers = iter(range(1, len(places)))
    children = []
    slots = iter(places[1:])
    for _ in range(sum(places)):
        children.append([next(numbers) if next(slots, False) else None for _ in "lr"])
    order = []
    waiting = []
    node = 0
    while waiting or node is not None:
        while node is not None:
            waiting.append(node)
            node = children[node][0]
        node = waiting.pop()
        order.append(node)
        node = children[node][1]
    return order


def search_tree(places, values):
    # Places the sorted values so that they rise from left to right.
    by_node = dict(zip(in_order(places), sorted(values), strict=True))
    return tree(places, [by_node[node] for node in range(len(by_node))])


def catalog(values):
    return {"catalog": {"$tree": values}}


def generate(seed):
    rng = random.Random(seed)
    samples = [catalog([50, 30, 70, None, 60]), catalog([50, 30, 50])]
    small = [
        catalog([]),
        catalog([5]),
        catalog([5, 5]),
        catalog([1_000_000]),
        catalog([1_000_000, 1, 1_000_000]),
        catalog([5, 6]),
        catalog([5, None, 4]),
        catalog([5, 3, 8, 1, 4, 7, 9]),
        # Each node fits its parent, but not the one above.
        catalog([5, 3, 8, 1, 6]),
        catalog([5, 3, 8, None, None, 4, 9]),
        catalog([5, 3, 8, None, 5]),
        catalog([5, 3, 8, None, None, 5]),
        catalog([5, None, 5, None, 5]),
        catalog([9, 4, None, None, 6, 5, 8]),
    ]
    for number in range(16):
        places = tree_places(rng, rng.randint(3, 5), rng.randint(2, 4))
        values = [rng.randint(1, 30) for _ in range(sum(places))]
        data = search_tree(places, values)
        if number % 2:
            # One number is slightly off.
            place = rng.choice([i for i, v in enumerate(data["$tree"]) if v])
            value = data["$tree"][place] + rng.choice([-9, -3, 3, 9])
            data["$tree"][place] = max(1, value)
        small.append({"catalog": data})
    large = []
    for places in (tree_places(rng, 400, 50), long_way_down(rng)):
        values = rng.sample(range(1, 1_000_001), k=sum(places))
        large.append({"catalog": search_tree(places, values)})
    return {"samples": samples, "small": small, "large": large}
