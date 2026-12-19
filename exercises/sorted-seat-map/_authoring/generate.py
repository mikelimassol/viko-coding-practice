"""Inputs only: the expected values come from solution.py."""

import random


def seat_map(rng, rows, seats, step):
    prices = []
    for row in range(rows):
        line = []
        for seat in range(seats):
            below = prices[row - 1][seat] if row else 1
            left = line[-1] if line else 1
            line.append(max(below, left) + rng.randint(0, step))
        prices.append(line)
    return prices


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "prices": [[20, 25, 40], [25, 30, 45], [30, 50, 60]],
            "customers": [[30, 2], [30, 3], [10, 3]],
        },
        {"prices": [[15, 15]], "customers": [[15, 1], [14, 1]]},
    ]
    small = [
        {"prices": [[5]], "customers": []},
        {"prices": [[5]], "customers": [[4, 1], [5, 1], [6, 1], [0, 1]]},
        {"prices": [[1], [2], [2], [9]], "customers": [[2, 4], [2, 2], [9, 4], [1, 1]]},
        {"prices": [[3, 3], [3, 3]], "customers": [[3, 1], [3, 2], [2, 2]]},
        {"prices": [[1, 10_000]], "customers": [[9_999, 1], [10_000, 1]]},
        # A row that starts cheaper than the row before it ends.
        {"prices": [[1, 8, 9], [2, 8, 9], [3, 9, 9]], "customers": [[3, 3], [8, 3]]},
    ]
    for _ in range(12):
        rows = rng.randint(2, 5)
        prices = seat_map(rng, rows, rng.randint(2, 6), 3)
        customers = [
            [rng.randint(0, prices[-1][-1] + 1), rng.randint(1, rows)]
            for _ in range(rng.randint(3, 7))
        ]
        small.append({"prices": prices, "customers": customers})
    prices = seat_map(rng, 100, 400, 6)
    highest = prices[-1][-1]
    # Budgets that end in the middle of most rows, far from both sides.
    customers = [
        [rng.randint(highest // 4, highest * 3 // 4), rng.randint(70, 100)]
        for _ in range(5_000)
    ]
    large = [{"prices": prices, "customers": customers}]
    return {"samples": samples, "small": small, "large": large}
