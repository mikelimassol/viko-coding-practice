"""Inputs only: the expected values come from solution.py."""

import random


def island(fuel, needed):
    return {"fuel": fuel, "needed": needed}


def generate(seed):
    rng = random.Random(seed)
    samples = [island([1, 4, 3], [3, 2, 3]), island([2, 1], [1, 3])]
    small = [
        island([0], [0]),
        island([5], [4]),
        island([4], [5]),
        island([3, 3, 3], [3, 3, 3]),
        island([0, 0, 9], [3, 3, 3]),
        island([5, 0, 5, 0], [2, 3, 2, 3]),
        # Enough to leave the first station, but not to get round from there.
        island([4, 0, 0, 8], [1, 2, 5, 4]),
        island([2, 0, 6, 1], [1, 4, 1, 3]),
        island([1, 1, 1], [0, 0, 4]),
    ]
    for _ in range(16):
        stations = rng.randint(3, 9)
        fuel = [rng.randint(0, 9) for _ in range(stations)]
        # Often just enough in all.
        needed = fuel.copy()
        rng.shuffle(needed)
        if rng.random() < 0.3:
            needed[0] += 1
        small.append(island(fuel, needed))
    # Gains and losses take turns. You get far from most stations, but not past the
    # one long road.
    fuel = [rng.randint(4, 9) for _ in range(20_000)]
    needed = [
        litres + 1 if station % 2 else litres - 3 for station, litres in enumerate(fuel)
    ]
    needed[14_999] = 20_000
    impossible = needed.copy()
    impossible[19_999] += 100
    large = [island(fuel, needed), island(fuel, impossible)]
    return {"samples": samples, "small": small, "large": large}
