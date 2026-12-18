# Time O(n log n), space O(n).
def rooms_needed(meetings):
    changes = []
    for start, end in meetings:
        changes.append((start, 1))
        changes.append((end, -1))
    # At the same minute, -1 sorts before 1, so a room is freed before it is needed.
    changes.sort()
    in_use = most = first_time = 0
    for time, change in changes:
        in_use += change
        if in_use > most:
            most, first_time = in_use, time
    return [most, first_time]
