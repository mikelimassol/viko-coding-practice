from bisect import bisect_left
from itertools import accumulate


# Space O(players).
class RaffleDraw:
    # Time O(players).
    def __init__(self, players):
        self._names = [name for name, _ in players]
        # The last number of each player. They never go down, so they are sorted.
        self._last = list(accumulate(tickets for _, tickets in players))

    # Time O(log players).
    def winner(self, number):
        if not 1 <= number <= self._last[-1]:
            raise ValueError("no such ticket")
        # The first player whose last number is high enough. Someone without tickets
        # has the same last number as the player before, so they are never the first.
        return self._names[bisect_left(self._last, number)]
