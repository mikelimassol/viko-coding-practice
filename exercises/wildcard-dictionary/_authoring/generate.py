"""Inputs only: the expected values come from solution.py."""

import random


NEW = "words = WildcardDictionary()"


def count(pattern):
    return {"check": f"words.count({pattern!r})"}


def random_script(rng):
    lines = [NEW]
    for _ in range(rng.randint(14, 28)):
        letters = rng.choices("abc", k=rng.randint(1, 4))
        if rng.random() < 0.6:
            lines.append(f"words.add({''.join(letters)!r})")
            continue
        for _ in range(rng.randint(0, 2)):
            letters[rng.randrange(len(letters))] = "."
        lines.append(count("".join(letters)))
    lines += [count("."), count(".."), count("a.."), count(".b.")]
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "script": [
                NEW,
                "words.add('cat')",
                "words.add('cot')",
                "words.add('coat')",
                count("c.t"),
            ]
        },
        {
            "script": [
                NEW,
                "words.add('sun')",
                "words.add('sun')",
                count("su"),
                count("..n"),
            ]
        },
    ]
    small = [
        {"script": [NEW, count("."), count("a")]},
        {"script": [NEW, "words.add('a')", count("a"), count("."), count("..")]},
        # A word inside a longer one.
        {
            "script": [
                NEW,
                "words.add('carpet')",
                count("car"),
                count("ca."),
                "words.add('car')",
                count("car"),
                count("ca."),
                count("carpe."),
            ]
        },
        {
            "script": [
                NEW,
                "words.add('ab')",
                "words.add('ba')",
                "words.add('bb')",
                count("a."),
                count(".b"),
                count(".."),
            ]
        },
        {
            "script": [
                NEW,
                "other = WildcardDictionary()",
                "words.add('a')",
                {"check": "other.count('a')"},
            ]
        },
    ]
    small += [random_script(rng) for _ in range(14)]
    # Six-letter words that look random, and each one again with two letters missing.
    large = [
        {
            "script": [
                NEW,
                "many = [''.join(chr(97 + n * 48_271 // 26**place % 26) "
                "for place in range(6)) for n in range(1, 20_001)]",
                "for word in many: words.add(word)",
                {
                    "check": "sum(words.count(word[:n % 4] + '.' + word[n % 4 + 1 : 5] "
                    "+ '.') for n, word in enumerate(many[::4]))"
                },
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
