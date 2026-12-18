"""Slow but obviously correct. It must time out on the large cases."""


def insert_maintenance_window(windows, new_window, gap):
    schedule = [*windows, new_window]
    merged = True
    while merged:
        merged = False
        for a in schedule:
            for b in schedule:
                if a is not b and a[0] - b[1] < gap and b[0] - a[1] < gap:
                    schedule = [window for window in schedule if window is not a and window is not b]
                    schedule.append([min(a[0], b[0]), max(a[1], b[1])])
                    merged = True
                    break
            if merged:
                break
    return sorted(schedule)
