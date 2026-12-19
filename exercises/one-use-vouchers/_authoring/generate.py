"""Inputs only: the expected values come from solution.py."""

import random


def drawer(vouchers, amount):
    return {"vouchers": vouchers, "amount": amount}


def generate(seed):
    rng = random.Random(seed)
    samples = [drawer([3, 1, 2, 5, 1], 6), drawer([4, 4], 10)]
    small = [
        drawer([], 1),
        drawer([7], 7),
        drawer([7], 14),
        drawer([7, 7], 7),
        drawer([7, 7], 14),
        drawer([2, 2, 2, 2], 6),
        drawer([9, 8, 10], 7),
        drawer([1, 1, 2, 2, 3, 3], 6),
        # Sorted as numbers, not as text.
        drawer([10, 2, 9, 3], 12),
        drawer([100, 50, 50, 100], 200),
    ]
    for _ in range(12):
        vouchers = [rng.randint(1, 6) for _ in range(rng.randint(5, 10))]
        small.append(drawer(vouchers, rng.randint(6, 15)))
    repeated = [5] * 10 + [7] * 10 + [12] * 10
    different = rng.sample(range(10, 80), k=30)
    rng.shuffle(repeated)
    large = [drawer(repeated, 120), drawer(different, 120)]
    return {"samples": samples, "small": small, "large": large}
