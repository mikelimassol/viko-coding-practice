"""Inputs only: the expected values come from solution.py."""

import random


def random_names(rng, count, letters, length):
    names = ["".join(rng.choices(letters, k=length)) for _ in range(count)]
    return list(dict.fromkeys(names))


def renaming(start, target, allowed):
    return {"start": start, "target": target, "allowed": allowed}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        renaming("cat", "dog", ["cot", "cog", "dog", "car", "dot"]),
        renaming("salt", "last", ["slat", "last", "lsat"]),
    ]
    small = [
        renaming("a", "a", []),
        renaming("web", "web", ["web", "web"]),
        renaming("a", "b", []),
        renaming("a", "b", ["b"]),
        renaming("a", "b", ["a", "c"]),
        renaming("ab", "ba", ["ba"]),
        renaming("ab", "cd", ["cd"]),
        # These letters are not next to each other, so it takes more than a swap.
        renaming("abc", "cba", ["cba"]),
        renaming("abc", "cba", ["cba", "cbc", "bac", "bca"]),
        renaming("abcd", "badc", ["bacd", "badc", "badc"]),
        # The target is not allowed, although the way there is.
        renaming("cat", "dog", ["cot", "cog", "dot"]),
        renaming("aaa", "bbb", ["aab", "abb", "bbb", "aba", "caa", "cba", "cbb"]),
        # The way out of the start is there, but it ends.
        renaming("aa", "dd", ["ab", "bb", "cd", "dc", "dd"]),
    ]
    for _ in range(16):
        names = random_names(rng, rng.randint(8, 16), "abcd", 3)
        small.append(renaming(names[0], names[1], rng.sample(names, k=len(names))))
    names = random_names(rng, 9_000, "abcdefgh", 5)[:7_999]
    # Nothing else has these letters, so every name is tried, for nothing.
    alone = "zyzyz"
    large = [
        renaming(names[0], alone, names + [alone]),
        renaming("aaaaa", "hhhhh", names + ["hhhhh"]),
    ]
    return {"samples": samples, "small": small, "large": large}
