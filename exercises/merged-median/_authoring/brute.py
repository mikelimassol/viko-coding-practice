"""Slow but obviously correct. It must time out on the large cases."""


def merged_median(first, second, moments):
    medians = []
    for a, b in moments:
        readings = sorted(first[:a] + second[:b])
        medians.append(readings[len(readings) // 2])
    return medians
