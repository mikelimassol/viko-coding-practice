"""Inputs only: the expected values come from solution.py."""

import random


def playlist(songs, first, last):
    return {"songs": {"$list": songs}, "first": first, "last": last}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        playlist([11, 12, 13, 14, 15], 1, 3),
        playlist([7, 8, 9], 1, 5),
    ]
    small = [
        playlist([], 0, 0),
        playlist([], 2, 4),
        playlist([5], 0, 0),
        playlist([5], 0, 9),
        playlist([5], 1, 1),
        playlist([1, 2], 0, 1),
        playlist([1, 2, 3, 4], 0, 3),
        playlist([1, 2, 3, 4], 0, 2),
        playlist([1, 2, 3, 4], 2, 3),
        playlist([1, 2, 3, 4], 2, 2),
        playlist([1, 2, 3, 4], 4, 6),
        playlist([1, 2, 3, 4], 1_000_000, 1_000_000),
    ]
    for _ in range(12):
        songs = [rng.randint(1, 20) for _ in range(rng.randint(3, 10))]
        first = rng.randint(0, len(songs))
        small.append(playlist(songs, first, first + rng.randint(0, 6)))
    songs = [rng.randint(1, 1_000_000) for _ in range(20_000)]
    large = [playlist(songs, 10, 19_980)]
    return {"samples": samples, "small": small, "large": large}
