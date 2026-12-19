"""Inputs only: the expected values come from solution.py."""

import random


def board(k, scores):
    lines = [f"board = KthHighestScore({k})"]
    lines += [{"check": f"board.add({score})"} for score in scores]
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [board(2, [50, 70, 70, 60]), board(1, [30, 10])]
    small = [
        board(1, [0]),
        board(1, [5, 5, 6, 6, 4]),
        board(2, [9, 9, 9]),
        board(3, [1, 2, 3, 4, 5]),
        board(3, [5, 4, 3, 2, 1]),
        # A score that fell out of the highest ones comes back.
        board(2, [1, 2, 3, 1, 2, 4, 3]),
        board(5, [1, 2, 3, 4]),
        {
            "script": [
                "board = KthHighestScore(1)",
                "other = KthHighestScore(1)",
                {"check": "board.add(8)"},
                {"check": "other.add(3)"},
                {"check": "board.add(5)"},
            ]
        },
    ]
    small += [
        board(
            rng.randint(1, 5),
            [rng.randint(0, 12) for _ in range(rng.randint(6, 16))],
        )
        for _ in range(12)
    ]
    # Scores in no particular order, and then a steady climb.
    large = [
        {
            "script": [
                "board = KthHighestScore(5_000)",
                "shown = [board.add(n * n % 600_011) for n in range(12_000)]",
                {"check": "shown[-1]"},
                {"check": "sum(score or 0 for score in shown)"},
                "for n in range(27_000): board.add(700_000 + n)",
                {"check": "board.add(0)"},
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
