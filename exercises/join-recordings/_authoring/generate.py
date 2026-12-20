"""Inputs only: the expected values come from solution.py."""

import random


def random_clips(rng, count, latest, longest):
    clips = []
    for _ in range(count):
        start = rng.randrange(latest)
        clips.append([start, start + rng.randint(1, longest)])
    return clips


def generate(seed):
    rng = random.Random(seed)
    samples = [
        [[30, 40], [0, 10], [5, 20], [20, 25]],
        [[0, 100], [10, 20], [90, 95]],
    ]
    small = [
        [],
        [[3, 7]],
        [[1, 2], [2, 3]],
        [[2, 3], [1, 2]],
        [[1, 2], [3, 4]],
        [[3, 4], [1, 2]],
        [[5, 9], [5, 9]],
        [[5, 9], [5, 6], [5, 12]],
        # The last one joins two that are far apart.
        [[0, 5], [20, 25], [4, 21]],
        # After a long clip come short ones, and the last is past its end.
        [[0, 50], [1, 2], [3, 4], [49, 60], [61, 62]],
        [[10, 20], [0, 30], [30, 31], [32, 33]],
        [[8, 9], [6, 7], [4, 5], [2, 3], [0, 1]],
    ]
    small += [random_clips(rng, rng.randint(4, 10), 40, 9) for _ in range(14)]
    large = [
        random_clips(rng, 12_000, 9_900_000, 100),
        random_clips(rng, 12_000, 9_900_000, 600),
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"clips": clips} for clips in group] for name, group in groups.items()
    }
