"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {"scans": [7, 3, 7, 5, 3]},
        {"scans": [4, 4, 4, 4]},
    ]
    small = [
        {"scans": []},
        {"scans": [1]},
        {"scans": [1_000_000]},
        {"scans": [9, 9]},
        {"scans": [2, 2, 2]},
        {"scans": [6, 1, 6, 1, 6]},
        {"scans": [1, 2, 3, 3, 2, 1]},
        {"scans": [1, 2, 3, 1, 2, 3, 3]},
    ]
    for _ in range(10):
        badges = rng.sample(range(1, 40), k=rng.randint(2, 5))
        scans = [badge for badge in badges for _ in range(rng.choice([2, 2, 4]))]
        if rng.random() < 0.7:
            scans.append(rng.randint(1, 40))
        rng.shuffle(scans)
        small.append({"scans": scans})
    # Everybody comes in before anybody leaves, and the last one in stays.
    badges = rng.sample(range(1, 1_000_000), k=9_999)
    leaving = rng.sample(badges, k=len(badges))
    large = [{"scans": [*badges, 1_000_000, *leaving]}]
    return {"samples": samples, "small": small, "large": large}
