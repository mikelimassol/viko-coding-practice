"""Inputs only: the expected values come from solution.py."""

import random


def town(buildings, existing, offers):
    return {"buildings": buildings, "existing": existing, "offers": offers}


def random_town(rng, buildings, existing, offers, highest):
    def pair():
        return rng.sample(range(buildings), k=2)

    return town(
        buildings,
        [pair() for _ in range(existing)],
        [[*pair(), rng.randint(1, highest)] for _ in range(offers)],
    )


def backwards(rng, size, total):
    # A line of numbers, joined from its end to its start. Some pairs in between go
    # all the way along the line so far.
    pairs = []
    for n in range(size - 2, -1, -1):
        pairs.append(rng.choice([[n, n + 1], [n + 1, n]]))
        if n % 300 == 0:
            pairs.append([size - 1, n])
    while len(pairs) < total:
        pairs.append([size - 1, rng.randrange(size // 10)])
    return pairs


def generate(seed):
    rng = random.Random(seed)
    samples = [
        town(4, [[0, 1]], [[1, 2, 5], [0, 2, 3], [2, 3, 4], [1, 3, 9]]),
        town(3, [], [[0, 1, 2]]),
    ]
    small = [
        town(1, [], []),
        town(2, [], []),
        town(2, [[1, 0]], [[0, 1, 4]]),
        town(2, [], [[0, 1, 4], [1, 0, 3], [0, 1, 8]]),
        town(3, [[0, 1], [1, 2], [2, 0]], []),
        # Each building has a cheap cable, but that leaves two groups.
        town(4, [], [[0, 1, 1], [2, 3, 1], [1, 2, 50], [0, 3, 40]]),
        town(5, [[0, 1], [2, 3]], [[0, 2, 7], [1, 3, 6], [3, 4, 2], [0, 4, 5]]),
        town(5, [[0, 1], [0, 1]], [[2, 3, 1], [3, 4, 1], [2, 4, 1]]),
    ]
    for _ in range(14):
        buildings = rng.randint(3, 6)
        small.append(random_town(rng, buildings, rng.randint(0, 2), rng.randint(4, 8), 9))
    # A big town in which many cables are there already.
    data = random_town(rng, 5_000, 3_000, 5_001, 1_000_000)
    order = rng.sample(range(5_000), k=5_000)
    data["offers"] += [
        [a, b, rng.randint(1, 1_000_000)]
        for a, b in zip(order, order[1:], strict=False)
    ]
    rng.shuffle(data["offers"])
    large = [data]
    # The cheapest offers join the buildings one after the other.
    line = backwards(rng, 5_000, 10_000)
    offers = [[a, b, cost] for cost, (a, b) in enumerate(line, start=1)]
    rng.shuffle(offers)
    large.append(town(5_000, [], offers))
    return {"samples": samples, "small": small, "large": large}
