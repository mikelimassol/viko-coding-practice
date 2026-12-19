"""Slow but obviously correct. It must time out on the large cases."""


class VersionedConfigStore:
    def __init__(self):
        self._changes = []

    def set(self, key, value, time):
        self._changes.append((key, value, time))

    def delete(self, key, time):
        self._changes.append((key, None, time))

    def get(self, key, time):
        current = None
        for changed_key, value, changed_at in self._changes:
            if changed_key == key and changed_at <= time:
                current = value
        return current
