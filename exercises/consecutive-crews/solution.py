from collections import Counter


# Time O(n log n), space O(n).
def consecutive_crews(levels, size):
    counts = Counter(levels)
    lowest = []
    for level in sorted(counts):
        # Nobody below them is left, so each of these has to start a crew.
        crews = counts[level]
        if crews == 0:
            continue
        for member in range(level, level + size):
            if counts[member] < crews:
                return None
            counts[member] -= crews
        lowest += [level] * crews
    return lowest
