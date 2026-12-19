class Entry:
    def __init__(self, user=None, session=None):
        self.user = user
        self.session = session
        self.older = self
        self.newer = self


# Time O(1) per call, space O(capacity).
# Python's OrderedDict works the same way inside.
class LruSessionCache:
    def __init__(self, capacity):
        self._capacity = capacity
        self._entries = {}
        # The entries form a ring in order of use. This one only marks where the ring
        # closes, so its newer is the oldest entry, and its older is the newest.
        self._ends = Entry()

    def get(self, user):
        entry = self._entries.get(user)
        if entry is None:
            return None
        self._unlink(entry)
        self._link_as_newest(entry)
        return entry.session

    def put(self, user, session):
        evicted = None
        if user in self._entries:
            self.end(user)
        elif len(self._entries) == self._capacity:
            evicted = self._ends.newer.user
            self.end(evicted)
        entry = Entry(user, session)
        self._entries[user] = entry
        self._link_as_newest(entry)
        return evicted

    def end(self, user):
        entry = self._entries.pop(user, None)
        if entry is not None:
            self._unlink(entry)

    def _unlink(self, entry):
        entry.older.newer = entry.newer
        entry.newer.older = entry.older

    def _link_as_newest(self, entry):
        entry.older = self._ends.older
        entry.newer = self._ends
        entry.older.newer = entry
        self._ends.older = entry
