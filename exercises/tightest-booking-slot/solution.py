import heapq


# Time O((slots + guests) * log(slots + guests)), space O(slots + guests).
def tightest_booking_slot(slots, times):
    by_start = sorted(range(len(slots)), key=lambda position: slots[position][0])
    assigned = [None] * len(times)
    # The slots that have started, with the shortest one first.
    started = []
    following = 0
    for guest in sorted(range(len(times)), key=lambda guest: times[guest]):
        time = times[guest]
        while following < len(slots) and slots[by_start[following]][0] <= time:
            position = by_start[following]
            start, end = slots[position]
            heapq.heappush(started, (end - start, position, end))
            following += 1
        # Slots that are over only matter when they are the first.
        while started and started[0][2] <= time:
            heapq.heappop(started)
        if started:
            assigned[guest] = started[0][1]
    return assigned
