"""Inputs only: the expected values come from solution.py."""

import random


def mirrored(rng, letters, half):
    start = "".join(rng.choices(letters, k=half))
    return start + rng.choice(["", "Z"]) + start[::-1]


def with_extra(code, position, extra):
    return code[:position] + extra + code[position:]


def generate(seed):
    rng = random.Random(seed)
    samples = [{"code": "ABCXBA"}, {"code": "TICKET"}]
    small = [
        {"code": "A"},
        {"code": "AA"},
        {"code": "AB"},
        {"code": "AAB"},
        {"code": "BAA"},
        {"code": "ABCBA"},
        {"code": "ABCA"},
        {"code": "ABCDA"},
        # The first difference is not the last one after removing the wrong side.
        {"code": "CUUCU"},
        {"code": "UCUUC"},
        {"code": "1A2B2A"},
    ]
    for _ in range(10):
        code = mirrored(rng, "AB1", rng.randint(2, 5))
        extra = rng.choice("AB1")
        small.append({"code": with_extra(code, rng.randint(0, len(code)), extra)})
    for _ in range(4):
        small.append({"code": "".join(rng.choices("AB", k=rng.randint(5, 9)))})
    code = mirrored(rng, "ABCDEFGH123", 49_990)
    large = [
        # The extra character is in the second half.
        {"code": with_extra(code, 70_000, "X")},
        # Two extra characters, so nothing helps.
        {"code": with_extra(with_extra(code, 70_000, "X"), 20_000, "Y")},
    ]
    return {"samples": samples, "small": small, "large": large}
