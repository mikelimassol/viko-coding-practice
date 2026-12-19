"""Inputs only: the expected values come from solution.py."""

import random


NEW = "pile = LowestPriceStack()"
CHEAPEST = {"check": "pile.cheapest()"}
TAKE = {"check": "pile.take()"}


def script(*lines):
    return {"script": [NEW, *lines]}


def add(name, price):
    return f"pile.add({name!r}, {price})"


def random_script(rng):
    lines = []
    for number in range(rng.randint(12, 24)):
        if rng.random() < 0.55:
            lines.append(add(f"p{number}", rng.randint(1, 6)))
        else:
            lines.append(TAKE)
        lines.append(CHEAPEST)
    return script(*lines)


def generate(seed):
    rng = random.Random(seed)
    samples = [
        script(
            'pile.add("boat", 70)',
            'pile.add("bridge", 40)',
            'pile.add("bird", 90)',
            CHEAPEST,
            TAKE,
            TAKE,
            CHEAPEST,
        ),
        script('pile.add("rose", 50)', 'pile.add("lily", 50)', CHEAPEST),
    ]
    small = [
        script(CHEAPEST, TAKE, CHEAPEST),
        script(add("a", 5), CHEAPEST, TAKE, CHEAPEST, TAKE),
        script(add("a", 5), TAKE, add("b", 9), CHEAPEST),
        # The same lowest price twice, and one of them is taken.
        script(add("a", 3), add("b", 3), TAKE, CHEAPEST, TAKE, CHEAPEST),
        script(add("a", 3), add("b", 8), add("c", 3), CHEAPEST, TAKE, CHEAPEST),
        script(add("a", 9), add("b", 10), add("c", 100), CHEAPEST),
        script(add("a", 4), add("b", 2), add("c", 1), TAKE, CHEAPEST, TAKE, CHEAPEST),
        script(
            "other = LowestPriceStack()",
            add("a", 4),
            {"check": "other.cheapest()"},
            CHEAPEST,
        ),
    ]
    small += [random_script(rng) for _ in range(12)]
    large = [
        # Every painting is cheaper than the ones below it, until all are taken.
        script(
            "for n in range(13_000): pile.add(f'p{n}', 900_000 - n)",
            {"check": "[pile.cheapest() == pile.take() for n in range(13_000)][::999]"},
            CHEAPEST,
        ),
        # Every painting is more expensive than the ones below it.
        script(
            "for n in range(13_000): pile.add(f'p{n}', n + 1)",
            {"check": "[(pile.cheapest(), pile.take()) for n in range(13_000)][::999]"},
        ),
        # A high pile with the cheapest one at the bottom, and a busy top.
        script(
            "for n in range(10_000): pile.add(f'p{n}', 500 + n * 37 % 1_009)",
            "seen = []",
            "for n in range(9_000): "
            "pile.add(f'q{n}', 490 + n % 20); seen.append(pile.cheapest()); pile.take()",
            {"check": "seen[::450]"},
        ),
    ]
    return {"samples": samples, "small": small, "large": large}
