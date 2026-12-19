"""Inputs only: the expected values come from solution.py."""

import random


def laboratory(start, factor, added, days, modulus):
    return {
        "start": start,
        "factor": factor,
        "added": added,
        "days": days,
        "modulus": modulus,
    }


def generate(seed):
    rng = random.Random(seed)
    samples = [laboratory(5, 3, 2, 3, 1_000), laboratory(5, 3, 2, 3, 100)]
    small = [
        laboratory(7, 3, 2, 0, 100),
        laboratory(107, 3, 2, 0, 100),
        laboratory(7, 3, 2, 1, 100),
        laboratory(0, 5, 0, 9, 11),
        laboratory(4, 0, 3, 5, 10),
        laboratory(4, 0, 3, 0, 10),
        # Nothing is multiplied, so it only grows by the same number each day.
        laboratory(4, 1, 3, 50, 1_000),
        laboratory(4, 2, 3, 6, 1),
        laboratory(1, 2, 0, 64, 1_000_000_007),
        # factor - 1 and the modulus have a divisor in common.
        laboratory(1, 11, 7, 12, 10),
        laboratory(10**9, 10**9, 10**9, 3, 10**9 + 7),
    ]
    for _ in range(14):
        small.append(
            laboratory(
                rng.randint(0, 50),
                rng.randint(0, 12),
                rng.randint(0, 30),
                rng.randint(1, 300),
                rng.randint(2, 500),
            )
        )
    large = [
        laboratory(123_456, 987_654, 321, 10**18, 10**9 + 7),
        laboratory(3, 1, 999_999_937, 10**18 - 1, 10**9),
        laboratory(17, 10**9 - 1, 12_345, 2**59 - 1, 999_999_998),
        laboratory(17, 6, 5, 864_197_532_086_419_753, 600_000_000),
    ]
    return {"samples": samples, "small": small, "large": large}
