from bisect import bisect_right


# Time O(1) for set and delete, O(log n) for get. Space O(n) for n changes.
class VersionedConfigStore:
    def __init__(self):
        # For each key, the times of its changes and the values from then on.
        self._times = {}
        self._values = {}

    def set(self, key, value, time):
        self._times.setdefault(key, []).append(time)
        self._values.setdefault(key, []).append(value)

    def delete(self, key, time):
        # None stands for "did not exist", so a deletion is one more version.
        self.set(key, None, time)

    def get(self, key, time):
        # Changes up to and including this time. The last of them counts.
        count = bisect_right(self._times.get(key, []), time)
        return self._values[key][count - 1] if count else None
