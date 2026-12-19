class Node:
    def __init__(self):
        self.following = {}
        # The best searches that pass through this node.
        self.best = []


# Time O(length of the text) for both, space O(total length of the searches).
class AutocompleteIndex:
    def __init__(self):
        self._root = Node()
        self._counts = {}

    def record(self, search):
        self._counts[search] = self._counts.get(search, 0) + 1
        node = self._root
        self._update_best(node, search)
        for character in search:
            node = node.following.setdefault(character, Node())
            self._update_best(node, search)

    def suggest(self, prefix):
        node = self._root
        for character in prefix:
            node = node.following.get(character)
            if node is None:
                return []
        return list(node.best)

    def _update_best(self, node, search):
        # Counts only go up, so no other search can enter the best three now.
        if search not in node.best:
            node.best.append(search)
        node.best.sort(key=lambda found: (-self._counts[found], found))
        del node.best[3:]
