## When to use it

When you look words up by their beginning. A trie is a tree of characters: each path from the root spells a prefix, and a flag marks where a whole word ends. Finding every word with a given prefix costs the length of the prefix, not the size of the dictionary.

## How to spot it

- Autocomplete, "starts with", or many lookups that share prefixes.
- Wildcards such as `.` that match any single character.
- Searching for many words at once, for example in a grid of letters.

## Template

```python
class Trie:
    def __init__(self):
        self.root = {}

    def add(self, word):
        node = self.root
        for char in word:
            node = node.setdefault(char, {})
        node["$"] = True  # a word ends here

    def has_prefix(self, prefix):
        node = self.root
        for char in prefix:
            if char not in node:
                return False
            node = node[char]
        return True
```

A wildcard means trying every child at that position, which is a small depth-first search.

## Common mistakes

- Forgetting the end-of-word flag, so `car` is reported as a word just because `card` was added.
- Choosing an end marker that can also be a letter in the input.
- Collecting all words under a prefix every time, when the task only needs the first few: keep a short sorted list in each node instead.
- Building the trie again for every query.
