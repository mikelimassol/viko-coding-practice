"""Slow but obviously correct. It must time out on the large cases."""


def count_stretches(trips, target):
    stretches = 0
    for first in range(len(trips)):
        moved = trips[first]
        for last in range(first + 1, len(trips)):
            moved += trips[last]
            if moved == target:
                stretches += 1
    return stretches
