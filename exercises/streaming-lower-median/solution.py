from heapq import heappush, heappushpop


# Time O(log n) for add and O(1) for median, space O(n).
class StreamingLowerMedian:
    def __init__(self):
        # The lower half, negated so that its highest time is on top. It holds as many
        # times as the upper half, or one more.
        self._lower = []
        self._upper = []

    def add(self, minutes):
        if len(self._lower) == len(self._upper):
            # The lower half grows, by the lowest time that belongs above it.
            heappush(self._lower, -heappushpop(self._upper, minutes))
        else:
            heappush(self._upper, -heappushpop(self._lower, -minutes))

    def median(self):
        return -self._lower[0] if self._lower else None
