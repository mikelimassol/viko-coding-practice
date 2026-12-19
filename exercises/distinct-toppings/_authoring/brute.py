"""Slow but obviously correct. It must time out on the large cases."""

from itertools import combinations


def distinct_toppings(portions, most):
    result = []
    for size in range(1, most + 1):
        choices = {tuple(sorted(choice)) for choice in combinations(portions, size)}
        result += [list(choice) for choice in sorted(choices)]
    return result
