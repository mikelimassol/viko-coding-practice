"""Slow but obviously correct. It must time out on the large cases."""


class AutocompleteIndex:
    def __init__(self):
        self._searches = []

    def record(self, search):
        self._searches.append(search)

    def suggest(self, prefix):
        counts = {}
        for search in self._searches:
            if search.startswith(prefix):
                counts[search] = counts.get(search, 0) + 1
        ranking = sorted(counts, key=lambda search: (-counts[search], search))
        return ranking[:3]
