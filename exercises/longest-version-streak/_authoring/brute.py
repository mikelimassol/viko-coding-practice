"""Slow but obviously correct. It must time out on the large cases."""


def longest_version_streak(versions):
    best = []
    for first in versions:
        last = first
        while last + 1 in versions:
            last += 1
        if not best or (last - first, last) > (best[1] - best[0], best[1]):
            best = [first, last]
    return best
