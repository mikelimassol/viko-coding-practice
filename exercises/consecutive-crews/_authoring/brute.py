"""Slow but obviously correct. It must time out on the large cases."""


def consecutive_crews(levels, size):
    waiting = list(levels)
    lowest = []
    while waiting:
        first = min(waiting)
        for level in range(first, first + size):
            if level not in waiting:
                return None
            waiting.remove(level)
        lowest.append(first)
    return lowest
