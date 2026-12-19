"""Slow but obviously correct. It must time out on the large cases."""


def most_profitable_stretch(results):
    stretches = []
    for first in range(len(results)):
        total = 0
        for last in range(first, len(results)):
            total += results[last]
            stretches.append((-total, last - first, first + 1, last + 1))
    _, _, first, last = min(stretches)
    return [first, last]
