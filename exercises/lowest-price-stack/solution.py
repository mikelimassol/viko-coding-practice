# Time O(1) for every method, space O(n).
class LowestPriceStack:
    def __init__(self):
        # Each painting, with the cheapest one from the bottom of the pile up to it.
        self._pile = []

    def add(self, name, price):
        cheapest = (price, name)
        if self._pile:
            _, cheapest_below = self._pile[-1]
            if cheapest_below[0] < price:
                cheapest = cheapest_below
        self._pile.append((name, cheapest))

    def take(self):
        if not self._pile:
            return None
        name, _ = self._pile.pop()
        return name

    def cheapest(self):
        if not self._pile:
            return None
        _, (_, name) = self._pile[-1]
        return name
