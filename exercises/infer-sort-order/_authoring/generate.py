"""Inputs only: the expected values come from solution.py."""

import random


def dictionary(rng, order, count, longest):
    words = {
        "".join(rng.choices(order, k=rng.randint(1, longest))) for _ in range(count)
    }
    return sorted(words, key=lambda word: [order.index(letter) for letter in word])


def generate(seed):
    rng = random.Random(seed)
    samples = [["ca", "cb", "ad"], ["ab", "a"]]
    small = [
        ["a"],
        ["hello"],
        ["z", "a"],
        ["a", "a"],
        ["a", "ab"],
        ["m", "k", "t", "m"],
        ["b", "a", "c"],
        # Nothing is known about most of these letters.
        ["zyx", "wvu"],
        # Only the first difference counts, so b and a say nothing here.
        ["xb", "ya"],
        # d comes first, then a and c in this order, and b anywhere after d.
        ["d", "a", "cda", "cbc"],
        ["dd", "db", "ab", "ccd"],
        ["tone", "ton"],
        ["ab", "ab", "abc"],
        ["ac", "ab", "bc", "bb", "ca"],
        # Each pair is fine, but all of them together go round in a circle.
        ["a", "b", "c", "ca", "cb", "cc", "ac"],
        ["xa", "xb", "yb", "yc", "zc", "za"],
    ]
    for number in range(14):
        order = rng.sample("abcdef", k=rng.randint(3, 6))
        words = dictionary(rng, order, rng.randint(3, 8), 3)
        if number % 4 == 0:
            rng.shuffle(words)
        small.append(words)
    letters = rng.sample("abcdefghijklmnopqrstuvwxyz", k=26)
    large = [dictionary(rng, letters, 5_000, 8)]
    # The same first letters again and again, so that few letters can be compared.
    large.append(
        [
            "".join(letters[:6]) + word
            for word in dictionary(rng, letters[:12], 5_000, 4)
        ]
    )
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"words": words} for words in group] for name, group in groups.items()
    }
