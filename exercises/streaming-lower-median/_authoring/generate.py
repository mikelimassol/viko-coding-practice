"""Inputs only: the expected values come from solution.py."""

import random


NEW = "times = StreamingLowerMedian()"
MEDIAN = {"check": "times.median()"}


def stream(values):
    lines = [NEW]
    for value in values:
        lines += [f"times.add({value})", MEDIAN]
    return {"script": lines}


def mixed_script(rng):
    # Several times in a row, and the median more than once in between.
    lines = [NEW]
    for _ in range(rng.randint(3, 5)):
        lines += [f"times.add({rng.randint(0, 20)})" for _ in range(rng.randint(1, 6))]
        lines += [MEDIAN] * rng.randint(1, 2)
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "script": [
                NEW,
                "times.add(30)",
                "times.add(10)",
                MEDIAN,
                "times.add(20)",
                MEDIAN,
            ]
        },
        {
            "script": [
                NEW,
                MEDIAN,
                "times.add(45)",
                "times.add(45)",
                "times.add(5)",
                MEDIAN,
            ]
        },
    ]
    small = [
        {"script": [NEW, MEDIAN, MEDIAN]},
        stream([0]),
        stream([7, 7, 7, 7]),
        stream([1, 2, 3, 4, 5, 6]),
        stream([6, 5, 4, 3, 2, 1]),
        stream([0, 1_000_000, 0, 1_000_000]),
        stream([1, 100, 2, 99, 3, 98]),
        {
            "script": [
                NEW,
                "other = StreamingLowerMedian()",
                "times.add(3)",
                {"check": "other.median()"},
                MEDIAN,
            ]
        },
    ]
    # Many times before the first median, from high to low.
    adds = [f"times.add({minutes})" for minutes in [9, 8, 7, 6, 5]]
    small.append({"script": [NEW, *adds, MEDIAN, MEDIAN, "times.add(1)", MEDIAN]})
    small += [mixed_script(rng) for _ in range(6)]
    small += [
        stream([rng.randint(0, 20) for _ in range(rng.randint(5, 14))])
        for _ in range(12)
    ]
    large = [
        {
            "script": [
                NEW,
                "shown = []",
                "for n in range(40_000): "
                "times.add(n * n % 600_011); shown.append(times.median())",
                {"check": "shown[-1]"},
                {"check": "sum(shown)"},
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
