# Time O(n), space O(n).
def insert_maintenance_window(windows, new_window, gap):
    start, end = new_window
    before, after = [], []
    for window in windows:
        if start - window[1] >= gap:
            before.append(window)
        elif window[0] - end >= gap:
            after.append(window)
        else:
            start, end = min(start, window[0]), max(end, window[1])
    return [*before, [start, end], *after]
