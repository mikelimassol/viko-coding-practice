"""Inputs only: the expected values come from solution.py."""

import random


def post(tag, words):
    return {"tag": tag, "words": words}


def random_post(rng, letters, count, longest, pieces):
    words = list(
        {"".join(rng.choices(letters, k=rng.randint(1, longest))) for _ in range(count)}
    )
    words.sort()
    rng.shuffle(words)
    return post("".join(rng.choices(words, k=pieces)), words)


def generate(seed):
    rng = random.Random(seed)
    samples = [
        post(
            "rainbowfishing", ["rain", "bow", "fishing", "rainbow", "fish", "in", "g"]
        ),
        post("summertimes", ["summer", "time", "times", "sum"]),
    ]
    small = [
        post("a", ["a"]),
        post("a", ["b"]),
        post("aa", ["a"]),
        # The last letter is left over.
        post("catsx", ["cat", "cats", "s"]),
        # The longest first word leads nowhere.
        post("planetree", ["planet", "plane", "tree", "ree"]),
        post("planetrees", ["planet", "plane", "tree", "trees", "r"]),
        # The longest first word needs more words in the end.
        post("abcdef", ["abcd", "e", "f", "ab", "cdef"]),
        # Two ways with two words each.
        post("abcde", ["abc", "de", "ab", "cde"]),
        post("abab", ["b", "ab", "aba", "a"]),
        post("aaaaaaaaa", ["aaaa", "aa", "aaa"]),
        post("nowhere", ["now", "here", "no", "where"]),
    ]
    for number in range(14):
        data = random_post(rng, "ab" if number % 2 else "abc", 6, 4, rng.randint(2, 5))
        if number % 5 == 0:
            data["tag"] += "c"
        small.append(data)
    tiles = ["a" * length for length in range(1, 8)]
    large = [
        post("a" * 200 + "b" + "a" * 199, [*tiles, "ab", "ba", "aaba"]),
        # Only the last letter makes it impossible.
        post("a" * 399 + "b", tiles),
        random_post(rng, "ab", 490, 12, 80),
    ]
    large[2]["tag"] = large[2]["tag"][:400]
    return {"samples": samples, "small": small, "large": large}
