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


def shop(prices, ranks):
    return {"prices": {"$tree": prices}, "ranks": ranks}


def generate(seed):
    rng = random.Random(seed)
    samples = [shop([40, 20, 60, 10, 30], [1, 4, 6]), shop([5, 3, 5], [3, 2])]
    small = [
        shop([], [1]),
        shop([], []),
        shop([8], [1, 2, 1]),
        shop([8, 5], []),
        shop([5, 4, None, 3, None, 2], [1, 2, 3, 4, 5]),
        shop([2, None, 3, None, 4], [3, 2, 1]),
        shop([5, 3, 7, None, 3, 5], [1, 2, 3, 4, 5, 6]),
        shop([4, None, 4, None, 4], [3, 4]),
        shop([9, 4, None, None, 6, 5, 8], [1_000_000, 5, 1, 3]),
    ]
    for _ in range(12):
        places = tree_places(rng, rng.randint(2, 5), rng.randint(1, 4))
        values = rng.sample(range(1, 60), k=sum(places))
        ranks = [rng.randint(1, len(values) + 1) for _ in range(rng.randint(1, 5))]
        small.append({"prices": search_tree(places, values), "ranks": ranks})
    places = tree_places(rng, 400, 50)
    count = sum(places)
    values = rng.sample(range(1, 1_000_001), k=count)
    ranks = [rng.randint(count // 2, count) for _ in range(1_000)]
    large = [{"prices": search_tree(places, values), "ranks": ranks}]
    return {"samples": samples, "small": small, "large": large}
