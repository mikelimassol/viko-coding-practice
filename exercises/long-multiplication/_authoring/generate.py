"""Inputs only: the expected values come from solution.py."""

import random

SIGNS = "0123456789abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWX"


def product(first, second, digits):
    return {"first": first, "second": second, "digits": digits}


def number(rng, digits, length):
    return rng.choice(digits[1:]) + "".join(rng.choices(digits, k=length - 1))


def generate(seed):
    rng = random.Random(seed)
    ten = "0123456789"
    samples = [product("12", "34", ten), product("ba", "bb", "ab")]
    small = [
        product("0", "0", ten),
        product("0", "789", ten),
        product("56", "0", ten),
        product("1", "907", ten),
        product("99", "99", ten),
        product("100", "20", ten),
        product("5", "5", ten),
        # The digits of our own numbers, but in another order.
        product("87", "79", "9876543210"),
        product("xox", "xxo", "ox"),
        # Capital and small letters.
        product("Aa", "bA", "aAbB"),
        product("f0", "ff", "0123456789abcdef"),
        product("X1", "1X", SIGNS),
    ]
    for _ in range(14):
        digits = "".join(rng.sample(SIGNS, k=rng.randint(2, 14)))
        lengths = rng.choices([1, 2, 3], k=2)
        small.append(
            product(*(number(rng, digits, length) for length in lengths), digits)
        )
    shuffled = "".join(rng.sample(SIGNS, k=60))
    large = [
        product(number(rng, ten, 300), number(rng, ten, 299), ten),
        product(number(rng, shuffled, 300), number(rng, shuffled, 300), shuffled),
        product("9" * 300, "9" * 300, ten),
    ]
    return {"samples": samples, "small": small, "large": large}
