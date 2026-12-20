"""Inputs only: the expected values come from solution.py."""

import random


def script(queue, late):
    return {
        "script": [
            f"queue = {queue + [None] * len(late)}".replace("'", '"'),
            f"queue_late_arrivals(queue, {late})".replace("'", '"'),
            {"check": "queue"},
        ]
    }


def people(rng, count, groups, letter):
    numbers = sorted(rng.randint(1, groups) for _ in range(count))
    return [[group, f"{letter}{place}"] for place, group in enumerate(numbers)]


def large_script(queue, late, free):
    return {
        "script": [
            f"queue = {queue} + [None] * {free}",
            f"late = {late}",
            "queue_late_arrivals(queue, late)",
            {"check": "queue[::97]"},
            {"check": "len(queue)"},
            {"check": "queue == sorted(queue, key=lambda person: person[0])"},
        ]
    }


def generate(seed):
    rng = random.Random(seed)
    samples = [
        script([[1, "Ann"], [2, "Bob"], [4, "Cem"]], [[2, "Dee"], [3, "Eli"]]),
        script([[5, "Fay"]], [[1, "Gus"], [5, "Hal"]]),
    ]
    small = [
        script([], []),
        script([], [[1, "a"], [2, "b"]]),
        script([[1, "a"], [2, "b"]], []),
        script([[3, "a"], [4, "b"]], [[1, "c"], [2, "d"]]),
        script([[1, "a"], [2, "b"]], [[3, "c"], [4, "d"]]),
        script([[2, "z"], [2, "y"]], [[2, "x"], [2, "a"]]),
        script([[7, "a"]], [[7, "b"], [7, "c"], [7, "d"]]),
        script([[1, "a"], [9, "b"], [10, "c"]], [[2, "d"], [10, "e"]]),
    ]
    small += [
        script(
            people(rng, rng.randint(1, 8), 6, "q"),
            people(rng, rng.randint(1, 8), 6, "n"),
        )
        for _ in range(12)
    ]
    large = [
        # Everyone late goes to a different place, and then everyone to the front.
        large_script(
            "[[n * 2 + 1, n] for n in range(20_000)]",
            "[[n * 2 + n % 2, -n] for n in range(1, 20_001)]",
            20_000,
        ),
        large_script(
            "[[n // 5 + 500, n] for n in range(20_000)]",
            "[[n // 50 + 101, -n] for n in range(20_000)]",
            20_000,
        ),
    ]
    return {"samples": samples, "small": small, "large": large}
