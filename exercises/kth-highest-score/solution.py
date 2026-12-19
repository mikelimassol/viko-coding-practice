from heapq import heappush, heappushpop


# Time O(log k) per score, space O(k).
class KthHighestScore:
    def __init__(self, k):
        self._k = k
        # The k highest different scores, with the lowest of them on top.
        self._highest = []
        self._known = set()

    def add(self, score):
        if score not in self._known:
            if len(self._highest) < self._k:
                heappush(self._highest, score)
                self._known.add(score)
            elif score > self._highest[0]:
                self._known.add(score)
                self._known.remove(heappushpop(self._highest, score))
        return self._highest[0] if len(self._highest) == self._k else None
