"""Inputs only: the expected values come from solution.py."""

import random


def sign(old, new, insert, delete, replace):
    return {
        "old": old,
        "new": new,
        "insert": insert,
        "delete": delete,
        "replace": replace,
    }


def word(rng, letters, length):
    return "".join(rng.choices(letters, k=length))


def generate(seed):
    rng = random.Random(seed)
    samples = [sign("hat", "cart", 2, 3, 4), sign("ab", "ac", 1, 1, 5)]
    small = [
        sign("", "", 1, 2, 3),
        sign("", "abc", 4, 1, 1),
        sign("abc", "", 1, 4, 1),
        sign("same", "same", 5, 5, 5),
        sign("a", "b", 7, 8, 9),
        sign("a", "b", 2, 3, 9),
        sign("abc", "xyz", 0, 5, 9),
        sign("abc", "xyz", 5, 5, 0),
        sign("abcd", "bcda", 3, 4, 5),
        sign("aab", "ab", 9, 1, 1),
        sign("ab", "aab", 1, 9, 1),
    ]
    for _ in range(16):
        old = word(rng, "abc", rng.randint(2, 6))
        new = word(rng, "abc", rng.randint(2, 6))
        small.append(sign(old, new, *(rng.randint(0, 9) for _ in range(3))))
    old = word(rng, "abcdefgh", 200)
    # The new text is the old one with many small changes.
    letters = [
        rng.choice([letter, letter, letter, "", rng.choice("abcdefgh"), letter + "a"])
        for letter in old
    ]
    new = "".join(letters)[:200]
    large = [sign(old, new, 7, 5, 11), sign(new, word(rng, "abcd", 200), 30, 45, 80)]
    return {"samples": samples, "small": small, "large": large}
