"""Inputs only: the expected values come from solution.py."""

import random


def random_formula(rng, characters, count):
    formula = "".join(rng.choices(characters, k=count))
    return formula + '"' if formula.count('"') % 2 else formula


def generate(seed):
    rng = random.Random(seed)
    samples = ["SUM(A1) + B2) * (C3", '((A1 & ":(" & B2)']
    small = [
        "",
        "A1",
        "(",
        ")",
        "()",
        ")(",
        "(()",
        "())",
        "(A1)(B2)",
        "))((",
        "((A1)",
        "(A1(B2)(C3)",
        '")("',
        '(")")',
        '(")"',
        '"("A1)',
        '"" ( ""',
        "[A1) {(B2}",
        "  ( A1 ",
        '("a")b")")',
    ]
    small += [random_formula(rng, '(())a"', rng.randint(6, 16)) for _ in range(14)]
    large = [
        # Too many closing brackets at first, then too many opening ones.
        random_formula(rng, "()))+", 75_000) + random_formula(rng, "((()+", 75_000),
        "(" * 60_000 + '"(" ' * 2_000 + ")" * 59_000,
    ]
    groups = {"samples": samples, "small": small, "large": large}
    return {
        name: [{"formula": formula} for formula in group]
        for name, group in groups.items()
    }
