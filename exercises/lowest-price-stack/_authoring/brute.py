"""Slow but obviously correct. It must time out on the large cases."""


class LowestPriceStack:
    def __init__(self):
        self._pile = []

    def add(self, name, price):
        self._pile.append((name, price))

    def take(self):
        return self._pile.pop()[0] if self._pile else None

    def cheapest(self):
        best = None
        for painting in self._pile:
            if best is None or painting[1] <= best[1]:
                best = painting
        return best[0] if best else None
