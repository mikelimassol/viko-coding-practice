"""Inputs only: the expected values come from solution.py."""

import random

MIRROR = dict(zip("ilmotuvwxbdpq", "ilmotuvwxdbqp", strict=True))


def turned(text):
    return "".join(MIRROR[letter] for letter in reversed(text))


def generate(seed):
    rng = random.Random(seed)
    samples = ["abodbood", "noon"]
    small = [
        "",
        "o",
        "a",
        # b alone isn't the same in a mirror.
        "b",
        "bd",
        "db",
        "bb",
        "bob",
        "bod",
        "level",
        "pqqp",
        "qpbdqp",
        "aaaaaa",
        "ooaoo",
        # Two pieces of the same length.
        "vwvaxix",
        "ebdebde",
        "toot",
        "xxxxx",
        "adboxodbz",
    ]
    for _ in range(14):
        half = "".join(rng.choices("bdpqox", k=rng.randint(1, 4)))
        noise = "".join(rng.choices("bdoxa", k=rng.randint(0, 5)))
        small.append(noise + half + rng.choice(["", "o", "b"]) + turned(half) + noise)
    half = "".join(rng.choices("bdpqilmotuvwx", k=240))
    large = [
        # Nearly everything is a mirror text, but never the whole of it.
        "o" * 480 + "b" + "o" * 719,
        "bd" * 270 + "o" + "bd" * 320 + "a" * 10,
        "".join(rng.choices("ox", k=400)) + half + turned(half) + "o" * 240,
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {name: [{"text": text} for text in group] for name, group in groups.items()}
