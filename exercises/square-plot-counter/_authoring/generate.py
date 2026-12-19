"""Inputs only: the expected values come from solution.py."""

import random

NEW = "field = SquarePlotCounter()"


def script(*lines):
    return {"script": [NEW, *lines]}


def add(x, y):
    return f"field.add_post({x}, {y})"


def remove(x, y):
    return f"field.remove_post({x}, {y})"


def count(x, y):
    return {"check": f"field.count_plots({x}, {y})"}


def random_script(rng, size):
    lines = []
    for _ in range(rng.randint(15, 30)):
        x, y = rng.randint(0, size), rng.randint(0, size)
        lines.append(rng.choices([add, remove], weights=[6, 1])[0](x, y))
        if rng.random() < 0.4:
            lines.append(count(rng.randint(0, size), rng.randint(0, size)))
    lines += [count(x, y) for x in (0, size) for y in (0, size)]
    return script(*lines)


def generate(seed):
    rng = random.Random(seed)
    samples = [
        script(add(0, 0), add(0, 2), add(2, 0), add(2, 2), count(0, 0)),
        script(
            add(1, 4),
            add(4, 1),
            add(4, 4),
            add(1, 7),
            add(4, 7),
            count(1, 1),
            remove(4, 4),
            count(1, 4),
        ),
    ]
    block = [add(x, y) for x in range(4) for y in range(4)]
    small = [
        script(count(0, 0), add(0, 0), count(0, 0)),
        # The same post twice is still one post, and it goes away at once.
        script(add(0, 0), add(0, 1), add(0, 1), add(1, 0), add(1, 1), count(0, 0)),
        script(add(5, 5), add(5, 6), add(6, 5), add(6, 5), remove(6, 5), count(6, 6)),
        script(remove(3, 3), add(3, 3), add(3, 4), add(4, 3), add(4, 4), count(4, 4)),
        # A rectangle, and a square that stands on its corner.
        script(add(0, 0), add(0, 3), add(2, 0), add(2, 3), count(0, 0), count(2, 3)),
        script(add(1, 0), add(0, 1), add(2, 1), add(1, 2), count(1, 0), count(0, 1)),
        # Plots in all four directions.
        script(*block, count(0, 0), count(1, 1), count(2, 1), count(3, 0), count(4, 4)),
        script(*block, remove(1, 1), count(0, 0), count(1, 1), count(2, 2)),
        script(
            "other = SquarePlotCounter()",
            add(0, 1),
            add(1, 0),
            add(1, 1),
            {"check": "other.count_plots(0, 0)"},
            count(0, 0),
        ),
        # (0, 0) has to count on the left and below too, not from the other end.
        script(add(0, 2), add(2, 2), add(2, 0), add(999, 0), add(999, 2), count(0, 0)),
    ]
    small += [random_script(rng, size) for size in (2, 3, 3, 4, 4, 5, 5, 6)]
    # Posts on slanting lines, so that there are many plots, and then scattered ones.
    places = "n % 200 * 5, (n % 200 * 5 + n // 200 * 10) % 1_000"
    counts = f"[field.count_plots({places}) for n in range(7_900)][::97]"
    scattered = "[field.count_plots(n * 7 % 1_000, n % 60) for n in range(7_900)][::97]"
    large = [
        script(
            "for x in range(0, 1_000, 5):\n"
            "    for y in range(20): field.add_post(x, (y * 10 + x) % 1_000)",
            {"check": counts},
            remove(500, 500),
            count(490, 490),
        ),
        script(
            "for n in range(4_000): field.add_post(n % 1_000, n * 389 % 60)",
            {"check": scattered},
        ),
    ]
    return {"samples": samples, "small": small, "large": large}
