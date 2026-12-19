"""Slow but obviously correct. It must time out on the large cases."""

from itertools import combinations


def one_use_vouchers(vouchers, amount):
    result = []
    for size in range(1, len(vouchers) + 1):
        fitting = {
            tuple(sorted(chosen))
            for chosen in combinations(vouchers, size)
            if sum(chosen) == amount
        }
        result += [list(chosen) for chosen in sorted(fitting)]
    return result
