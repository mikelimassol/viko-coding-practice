"""Slow but obviously correct. It must time out on the large cases."""


class LruSessionCache:
    def __init__(self, capacity):
        self._capacity = capacity
        # Pairs of user and session, the longest unused first.
        self._sessions = []

    def get(self, user):
        for pair in self._sessions:
            if pair[0] == user:
                self.end(user)
                self._sessions.append(pair)
                return pair[1]
        return None

    def put(self, user, session):
        self.end(user)
        evicted = None
        if len(self._sessions) == self._capacity:
            evicted = self._sessions[0][0]
            self.end(evicted)
        self._sessions.append((user, session))
        return evicted

    def end(self, user):
        self._sessions = [pair for pair in self._sessions if pair[0] != user]
