"""Inputs only: the expected values come from solution.py."""

import random


NEW = "index = AutocompleteIndex()"


def suggest(prefix):
    return {"check": f"index.suggest({prefix!r})"}


def random_script(rng):
    lines = [NEW]
    for _ in range(rng.randint(12, 26)):
        text = "".join(rng.choices("ab ", weights=[5, 4, 1], k=rng.randint(1, 4)))
        if rng.random() < 0.65:
            lines.append(f"index.record({text!r})")
        else:
            lines.append(suggest(text[: rng.randint(0, 2)]))
    lines += [suggest(""), suggest("a"), suggest("ab")]
    return {"script": lines}


def generate(seed):
    rng = random.Random(seed)
    samples = [
        {
            "script": [
                NEW,
                "index.record('paris')",
                "index.record('park')",
                "index.record('park')",
                suggest("pa"),
            ]
        },
        {
            "script": [
                NEW,
                "index.record('tea')",
                "index.record('ten')",
                "index.record('tent')",
                "index.record('team')",
                suggest("te"),
            ]
        },
    ]
    small = [
        {"script": [NEW, suggest(""), suggest("a")]},
        {"script": [NEW, "index.record('a')", suggest("a"), suggest("ab")]},
        {"script": [NEW, "index.record('abc')", suggest(""), suggest("b")]},
        # The fourth one overtakes the others, one search at a time.
        {
            "script": [
                NEW,
                *(f"index.record('{word}')" for word in ["xa", "xb", "xc", "xd"]),
                suggest("x"),
                "index.record('xd')",
                suggest("x"),
                "index.record('xc')",
                suggest("x"),
                "index.record('xc')",
                suggest("x"),
                suggest(""),
            ]
        },
        # A space comes before the letters.
        {
            "script": [
                NEW,
                "index.record('new york')",
                "index.record('news')",
                "index.record('new')",
                suggest("new"),
                suggest("new "),
            ]
        },
        {
            "script": [
                NEW,
                "other = AutocompleteIndex()",
                "index.record('a')",
                {"check": "other.suggest('a')"},
            ]
        },
        # Changing the answer must not change the index.
        {
            "script": [
                NEW,
                "index.record('ab')",
                "index.suggest('a').clear()",
                suggest("a"),
            ]
        },
    ]
    small += [random_script(rng) for _ in range(12)]
    # Many different searches, and prefixes that thousands of them share.
    large = [
        {
            "script": [
                NEW,
                "searches = [''.join(chr(97 + int(digit)) "
                "for digit in f'{n * n % 99_991:05}') for n in range(20_000)]",
                "for search in searches[:10_000]: index.record(search)",
                {
                    "check": "sum(len(index.suggest(search[:n % 3])[0]) "
                    "for n, search in enumerate(searches[:9_990]))"
                },
                "for search in searches[10_000:]: "
                "index.record(search); index.suggest(search[:1])",
                suggest(""),
                suggest("b"),
                suggest("cd"),
            ]
        }
    ]
    return {"samples": samples, "small": small, "large": large}
