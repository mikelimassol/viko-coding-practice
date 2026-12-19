# Time O(first * second), space O(second).
def shared_subsequence(first, second, minutes):
    # The most minutes with the songs of first so far and each beginning of second.
    best = [0] * (len(second) + 1)
    for song in first:
        previous = best
        best = [0]
        for position, other in enumerate(second):
            if song == other:
                best.append(previous[position] + minutes[song])
            else:
                best.append(max(previous[position + 1], best[position]))
    return best[-1]
