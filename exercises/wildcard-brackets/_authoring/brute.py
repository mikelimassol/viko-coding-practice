"""Slow but obviously correct. It must time out on the large cases."""

from itertools import product


def is_balanced(text):
    opened = 0
    for character in text:
        opened += 1 if character == "(" else -1
        if opened < 0:
            return False
    return opened == 0


def wildcard_brackets(printout):
    fewest = None
    for hidden in product(["", "(", ")"], repeat=printout.count("?")):
        smudges = iter(hidden)
        text = "".join(next(smudges) if c == "?" else c for c in printout)
        brackets = sum(1 for bracket in hidden if bracket)
        if is_balanced(text) and (fewest is None or brackets < fewest):
            fewest = brackets
    return fewest
