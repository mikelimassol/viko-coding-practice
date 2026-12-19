"""Slow but obviously correct. It must time out on the large cases."""


def rotated_log_search(log, times):
    positions = []
    for time in times:
        best = None
        for position, second in enumerate(log):
            if second >= time and (best is None or second < log[best]):
                best = position
        positions.append(best)
    return positions
