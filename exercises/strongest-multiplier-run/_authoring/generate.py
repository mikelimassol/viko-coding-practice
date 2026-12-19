"""Inputs only: the expected values come from solution.py."""

import random


def long_game(rng, count, strong):
    # Mostly 1 and -1, with a few larger ones, so that the scores stay small enough.
    multipliers = rng.choices([1, -1], weights=[5, 1], k=count)
    for place in rng.sample(range(count), k=strong):
        multipliers[place] = rng.choice([2, 3, -2, -3, 5])
    return multipliers


def generate(seed):
    rng = random.Random(seed)
    samples = [[2, -3, 1, -2, 0, 5], [1, 4, 1, -1, 2]]
    small = [
        [5],
        [0],
        [-4],
        [-4, -3],
        [-4, 0, -3],
        [-1, 0, 0],
        [1, 1, 1],
        [-1, 1, -1],
        # With three negative ones, one end has to stay out.
        [-2, 3, -4, 5, -1],
        [-5, 2, -1, 2, -3, 2],
        # The run goes over two negative ones that are far apart.
        [3, -1, 2, 2, 1, -1, 3],
        [2, 2, 0, -3, 1, -1, 1, 0, 4],
        [1, -1, 1, -1, 3],
        [-9, 1, 1, -9, 1, 9, 0, 9, 9, 9],
    ]
    for number in range(14):
        values = [-3, -2, -1, 1, 2] if number % 2 else [-2, -1, -1, 0, 1, 1, 2]
        small.append(rng.choices(values, k=rng.randint(4, 10)))
    with_zeros = long_game(rng, 10_000, 50)
    for place in range(300, 10_000, 1_900):
        with_zeros[place] = 0
    large = [long_game(rng, 10_000, 20), with_zeros, [1] * 4_000 + [-1] + [1] * 5_000]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"multipliers": multipliers} for multipliers in group]
        for name, group in groups.items()
    }
