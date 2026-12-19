"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    rng = random.Random(seed)
    samples = [{"message": "1025"}, {"message": "305"}]
    messages = [
        "0",
        "7",
        "00",
        "05",
        "10",
        "20",
        "25",
        "26",
        "99",
        "100",
        "111",
        "2626",
        "1010",
        "0110",
        "12121212",
        "2525252",
    ]
    messages += [
        "".join(rng.choices("0123456789", [3, 6, 6, 1, 1, 2, 2, 1, 1, 1], k=length))
        for length in range(4, 16)
    ]
    large = [
        {"message": "1" * 300},
        {"message": "".join(rng.choices("012345", [1, 4, 4, 1, 1, 1], k=300))},
    ]
    small = [{"message": message} for message in messages]
    return {"samples": samples, "small": small, "large": large}
