"""Inputs only: the expected values come from solution.py."""

import random


def balanced(rng, pairs):
    text = []
    to_open, opened = pairs, 0
    while to_open or opened:
        if to_open and (opened == 0 or rng.random() < 0.5):
            text.append("(")
            to_open -= 1
            opened += 1
        else:
            text.append(")")
            opened -= 1
    return text


def smudged(rng, pairs, share):
    # Some brackets are covered, and some smudges are between the brackets.
    text = ["?" if rng.random() < share else c for c in balanced(rng, pairs)]
    for _ in range(int(pairs * share)):
        text.insert(rng.randint(0, len(text)), "?")
    return "".join(text)


def generate(seed):
    rng = random.Random(seed)
    samples = [{"printout": "(?)?)"}, {"printout": ")?("}]
    small = [
        "",
        "?",
        "()",
        "(",
        ")",
        "(?",
        "?)",
        "?(",
        ")?",
        "??",
        "(())()",
        "((?)",
        # As many smudges as needed, but on the wrong side.
        "?((",
        "))??",
        "??((",
        "(??)((?)",
        "?)(?",
        "?)?(",
        "((?)??",
        "(?(?)))?)",
        "()())?",
    ]
    for _ in range(8):
        small.append(smudged(rng, rng.randint(3, 5), 0.3))
    for _ in range(8):
        small.append("".join(rng.choices("(()))?", k=rng.randint(5, 14))))
    solvable = smudged(rng, 7_000, 0.4)
    # The smudges come too early for the last brackets.
    hopeless = smudged(rng, 7_000, 0.4) + "()" * 500 + "("
    nested = "(" * 9_990 + "?" * 20 + ")" * 9_990
    return {
        "samples": samples,
        "small": [{"printout": printout} for printout in small],
        "large": [{"printout": text} for text in (solvable, hopeless, nested)],
    }
