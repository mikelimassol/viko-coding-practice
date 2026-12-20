"""Inputs only: the expected values come from solution.py."""

import random


def random_group(rng, depth):
    group = []
    for _ in range(rng.randint(0, 3)):
        if depth > 0 and rng.random() < 0.6:
            group.append(random_group(rng, depth - 1))
        else:
            group.append(rng.randint(0, 9))
    return group


def deep_plan(rng, levels, inner, single):
    # Most of the work is in small groups at the very bottom.
    group = [[rng.randint(0, 99), rng.randint(0, 99)] for _ in range(inner)]
    for _ in range(levels):
        others = [] if rng.random() < single else [rng.randint(0, 9), []]
        group = [*others, group]
        rng.shuffle(group)
    return group


def generate(seed):
    rng = random.Random(seed)
    samples = [[4, [1, 2], 3], [[[5]], [2, [1, 1]]]]
    small = [
        [],
        [7],
        [1, 2, 3],
        [[]],
        [[7]],
        [[[[7]]]],
        [[3, 4]],
        [[[3, 4]]],
        # An empty group is one of the things in a group.
        [[5, []]],
        [[[], [5]]],
        [[], 5, []],
        [[0, 0], 0],
        [1, [1, [1, [1, [1]]]]],
        [[[[[1], 1], 1], 1], 1],
        [[1, 2], [3], [4, 5, 6]],
    ]
    small += [random_group(rng, 4) + [random_group(rng, 4)] for _ in range(14)]
    large = [deep_plan(rng, 88, 13_000, 0), deep_plan(rng, 88, 13_000, 0.3)]
    groups = {"samples": samples, "small": small, "large": large}
    return {name: [{"plan": plan} for plan in group] for name, group in groups.items()}
