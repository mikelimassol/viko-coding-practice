"""Inputs only: the expected values come from solution.py."""

import random


SONGS = ["sun", "rain", "moon", "wind", "snow", "fire", "star", "sea", "road", "home"]


def trip(rng, first, second):
    names = sorted(set(first + second))
    return {
        "first": first,
        "second": second,
        "minutes": {name: rng.randint(1, 60) for name in names},
    }


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "first": ["sun", "rain", "moon"],
            "second": ["rain", "moon", "sun"],
            "minutes": {"sun": 9, "rain": 3, "moon": 4},
        },
        {
            "first": ["sun", "sun"],
            "second": ["sun", "moon", "sun"],
            "minutes": {"sun": 9, "moon": 4},
        },
    ]
    small = [
        trip(rng, [], []),
        trip(rng, ["sun"], []),
        trip(rng, [], ["sun"]),
        trip(rng, ["sun"], ["sun"]),
        trip(rng, ["sun"], ["moon"]),
        trip(rng, SONGS[:5], SONGS[:5]),
        trip(rng, SONGS[:5], SONGS[4::-1]),
        trip(rng, ["sun"] * 4, ["sun"] * 2),
        trip(rng, ["sun", "moon"] * 3, ["moon", "sun"] * 3),
    ]
    for _ in range(14):
        songs = SONGS[: rng.randint(3, 6)]
        first = rng.choices(songs, k=rng.randint(3, 8))
        second = rng.choices(songs, k=rng.randint(3, 8))
        small.append(trip(rng, first, second))
    large = [trip(rng, rng.choices(SONGS, k=200), rng.choices(SONGS, k=200))]
    return {"samples": samples, "small": small, "large": large}
