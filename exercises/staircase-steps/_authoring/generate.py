"""Inputs only: the expected values come from solution.py."""

import random


def tower(stairs, sizes, broken):
    return {"stairs": stairs, "sizes": sizes, "broken": broken}


def generate(seed):
    rng = random.Random(seed)
    samples = [tower(4, [1, 2], []), tower(4, [1, 2], [2])]
    small = [
        tower(1, [1], []),
        tower(1, [1], [1]),
        tower(1, [2], []),
        tower(3, [10, 1], []),
        tower(5, [1, 2], [5]),
        tower(6, [2], []),
        tower(7, [2], []),
        tower(6, [1, 2], [3, 4]),
        tower(6, [3, 1], [1, 2]),
        tower(9, [10, 4, 5], []),
        tower(3, [1], [1, 2, 3]),
    ]
    for _ in range(12):
        stairs = rng.randint(5, 14)
        sizes = rng.sample(range(1, 6), k=rng.randint(2, 4))
        broken = rng.sample(range(1, stairs), k=rng.randint(0, stairs // 3))
        small.append(tower(stairs, sizes, broken))
    broken = rng.sample(range(1, 300), k=30)
    large = [tower(300, [2, 1, 3, 5, 4], []), tower(300, [4, 1, 10, 3, 2], broken)]
    return {"samples": samples, "small": small, "large": large}
