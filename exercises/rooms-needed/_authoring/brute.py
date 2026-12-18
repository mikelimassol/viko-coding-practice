"""Slow but obviously correct. It must time out on the large cases."""


def rooms_needed(meetings):
    # The number of rooms in use only goes up when a meeting starts.
    best = [0, 0]
    for time in sorted(start for start, _ in meetings):
        in_use = sum(1 for start, end in meetings if start <= time < end)
        if in_use > best[0]:
            best = [in_use, time]
    return best
