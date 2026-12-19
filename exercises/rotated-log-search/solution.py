from bisect import bisect_left


# Time O((q + 1) log n): one search for the oldest entry, and one for each of the
# q times. Space O(1) besides the result.
def rotated_log_search(log, times):
    oldest = find_oldest(log)
    newest_time = log[-1]
    positions = []
    for time in times:
        if time <= newest_time:
            # log[oldest:] holds the earlier entries, up to log[-1].
            positions.append(bisect_left(log, time, oldest))
        else:
            # log[:oldest] holds the later ones.
            position = bisect_left(log, time, 0, oldest)
            positions.append(position if position < oldest else None)
    return positions


def find_oldest(log):
    low, high = 0, len(log) - 1
    while low < high:
        middle = (low + high) // 2
        if log[middle] > log[high]:
            # The jump back in time is to the right of the middle.
            low = middle + 1
        else:
            high = middle
    return low
