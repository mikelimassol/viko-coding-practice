"""Slow but obviously correct. It must time out on the large cases."""


class KthHighestScore:
    def __init__(self, k):
        self._k = k
        self._scores = []

    def add(self, score):
        self._scores.append(score)
        ranking = sorted(set(self._scores), reverse=True)
        return ranking[self._k - 1] if len(ranking) >= self._k else None
