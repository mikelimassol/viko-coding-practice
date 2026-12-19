"""Slow but obviously correct. It must time out on the large cases."""


class StreamingLowerMedian:
    def __init__(self):
        self._times = []

    def add(self, minutes):
        self._times.append(minutes)

    def median(self):
        if not self._times:
            return None
        return sorted(self._times)[(len(self._times) - 1) // 2]
