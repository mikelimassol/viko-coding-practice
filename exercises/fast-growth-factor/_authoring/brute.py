"""Slow but obviously correct. It must time out on the large cases."""


def fast_growth_factor(start, factor, added, days, modulus):
    for _ in range(days):
        start = start * factor + added
        start %= modulus
    return start % modulus
