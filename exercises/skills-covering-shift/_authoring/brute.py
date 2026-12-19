"""Slow but obviously correct. It must time out on the large cases."""


def skills_covering_shift(on_call, required):
    best = []
    for first in range(len(on_call)):
        counts = dict.fromkeys(required, 0)
        for last in range(first, len(on_call)):
            if on_call[last] in counts:
                counts[on_call[last]] += 1
                if all(counts[skill] >= required[skill] for skill in required):
                    if not best or last - first < best[1] - best[0]:
                        best = [first, last]
                    break
    return best
