"""Inputs only: the expected values come from solution.py."""

import random


def museum(slots, times):
    return {"slots": slots, "times": times}


def random_slots(rng, count, latest, longest):
    slots = []
    for _ in range(count):
        start = rng.randint(0, latest - 1)
        slots.append([start, min(latest, start + rng.randint(1, longest))])
    return slots


def generate(seed):
    rng = random.Random(seed)
    samples = [
        museum([[540, 660], [600, 630], [600, 720]], [610, 630, 660, 500]),
        museum([[0, 30], [10, 40], [20, 25]], [15, 15, 22]),
    ]
    small = [
        museum([], []),
        museum([], [5]),
        museum([[1, 2]], []),
        museum([[3, 5]], [2, 3, 4, 5, 6]),
        museum([[0, 1_000_000]], [1_000_000, 0, 999_999]),
        museum([[2, 9], [2, 9], [2, 9]], [2, 8]),
        # The same length, and the one that starts later is first in the list.
        museum([[5, 15], [0, 10]], [7, 3, 12]),
        museum([[0, 100], [10, 90], [20, 80], [30, 70]], [95, 85, 75, 50, 25, 15, 5]),
        # The shortest slot is over, and an older and longer one is still open.
        museum([[0, 50], [10, 12], [11, 14]], [11, 12, 13, 14, 49]),
        museum([[0, 5], [10, 15]], [12, 7, 2]),
    ]
    for _ in range(14):
        slots = random_slots(rng, rng.randint(3, 9), 30, 12)
        times = [rng.randint(0, 31) for _ in range(rng.randint(4, 10))]
        small.append(museum(slots, times))
    # Thousands of slots are open at the same time.
    wide = [
        [rng.randint(0, 200_000), rng.randint(800_000, 1_000_000)]
        for _ in range(10_000)
    ]
    times = [rng.randint(0, 1_000_000) for _ in range(10_000)]
    # Most slots are over before the guests come, and only the longest are still open.
    early = random_slots(rng, 9_900, 400_000, 100_000)
    early += [
        [rng.randint(0, 300_000), rng.randint(600_000, 900_000)] for _ in range(100)
    ]
    late = [rng.randint(400_000, 1_000_000) for _ in range(10_000)]
    large = [museum(wide, times), museum(early, late)]
    return {"samples": samples, "small": small, "large": large}
