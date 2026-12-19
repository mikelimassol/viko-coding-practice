"""Inputs only: the expected values come from solution.py."""

import random


def generate(seed):
    sizes = [(1, 1), (1, 10), (2, 2), (2, 9), (3, 1), (3, 3), (4, 1), (4, 2), (4, 3)]
    sizes += [(4, 4), (5, 2), (5, 3), (5, 5), (6, 2), (6, 4), (8, 3)]
    return {
        "samples": [{"boxes": 3, "depth": 2}, {"boxes": 2, "depth": 1}],
        "small": [{"boxes": boxes, "depth": depth} for boxes, depth in sizes],
        "large": [{"boxes": 13, "depth": 2}],
    }
