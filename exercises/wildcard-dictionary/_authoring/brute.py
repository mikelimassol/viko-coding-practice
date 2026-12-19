"""Slow but obviously correct. It must time out on the large cases."""


class WildcardDictionary:
    def __init__(self):
        self._words = []

    def add(self, word):
        if word not in self._words:
            self._words.append(word)

    def count(self, pattern):
        count = 0
        for word in self._words:
            if len(word) == len(pattern):
                if all(a in (".", b) for a, b in zip(pattern, word)):
                    count += 1
        return count
