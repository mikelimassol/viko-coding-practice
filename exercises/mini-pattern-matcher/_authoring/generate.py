"""Inputs only: the expected values come from solution.py."""

import random


def search(pattern, names):
    return {"pattern": pattern, "names": names}


def random_pattern(rng, letters, count):
    return "".join(
        rng.choice(letters) + rng.choice(["", "+", "?"]) for _ in range(count)
    )


def generate(seed):
    rng = random.Random(seed)
    samples = [
        search("colou?r", ["color", "colour", "colouur"]),
        search("b_+k", ["book", "bk", "back", "books"]),
    ]
    small = [
        search("a", ["a", "", "b", "aa"]),
        search("a?", ["", "a", "aa"]),
        search("a+", ["", "a", "aaaa", "aab"]),
        search("_", ["", "x", "xy"]),
        search("_+", ["", "x", "xyz"]),
        # The same name twice.
        search("cat", ["cat", "cats", "cat", "concat"]),
        # The plus must leave one letter for the part after it.
        search("a+a", ["a", "aa", "aaa"]),
        search("_+ab", ["ab", "abab", "aab", "abb"]),
        search("a?a?aa", ["a", "aa", "aaa", "aaaa", "aaaaa"]),
        search("a+b?a+", ["aa", "aba", "ab", "abba", "a"]),
        search("x_?y+z?", ["xy", "xay", "xyyz", "xyz", "xz", "xabyz"]),
    ]
    for _ in range(14):
        names = ["".join(rng.choices("ab", k=rng.randint(0, 6))) for _ in range(7)]
        small.append(search(random_pattern(rng, "aab_", rng.randint(2, 5)), names))
    many = ["".join(rng.choices("ab", k=200 - number)) for number in range(8)]
    large = [
        search(
            "a?" * 60 + "a" * 60,
            ["a" * 59, "a" * 60, "a" * 119, "a" * 121, "a" * 90 + "b", "a" * 100],
        ),
        search(
            "_+a+" * 49 + "c", [name + "c" for name in many] + ["a" * 199, "a" * 200]
        ),
        search("a+_?" * 50, ["a" * 200, "a" * 199 + "b", "a" * 198 + "bb", "a" * 49]),
    ]
    large[1]["names"] = [name[-200:] for name in large[1]["names"]]
    return {"samples": samples, "small": small, "large": large}
