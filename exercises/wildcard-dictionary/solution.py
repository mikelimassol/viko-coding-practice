class Node:
    def __init__(self):
        self.following = {}
        self.is_word = False


# Time O(length) for add. A count follows one path, or up to 26 for each dot.
# Space O(total length of the words).
class WildcardDictionary:
    def __init__(self):
        self._root = Node()

    def add(self, word):
        node = self._root
        for letter in word:
            node = node.following.setdefault(letter, Node())
        node.is_word = True

    def count(self, pattern):
        # All places in the dictionary that fit the pattern so far.
        nodes = [self._root]
        for character in pattern:
            if character == ".":
                nodes = [after for node in nodes for after in node.following.values()]
            else:
                nodes = [
                    node.following[character]
                    for node in nodes
                    if character in node.following
                ]
        return sum(node.is_word for node in nodes)
