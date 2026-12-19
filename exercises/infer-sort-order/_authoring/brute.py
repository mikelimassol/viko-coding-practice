"""Slow but obviously correct. It must time out on the large cases."""

from itertools import permutations


def infer_sort_order(words):
    letters = sorted(set("".join(words)))
    for order in permutations(letters):
        if words == sorted(words, key=lambda word: [order.index(c) for c in word]):
            return "".join(order)
    return None
