## Idea

Store the searches in a tree of characters, called a trie. Each node stands for a prefix, and keeps the three best searches that start with it. A question then only has to walk to the right node.

## How the code works

1. Every `Node` has the characters that may follow, and the list `best`.
2. `record` raises the count of the search, then walks along its characters and updates `best` in every node on the way, the root included.
3. `_update_best` adds the search if it isn't there, sorts by `(-count, text)` and cuts the list after three.
4. `suggest` walks along the prefix. If there is no way on, nothing starts with it. Otherwise it returns a copy of the stored list.

## Why it is correct

Only the count of one search changes at a time, and it only goes up. So in each node, only this search can enter the best three or move up. All the others keep their order. It starts with exactly the prefixes on its path, so these are the only nodes that need an update.

## Complexity

- **Time:** O(l) for both methods with a text of l characters, since sorting at most four entries takes constant time. Comparing long texts adds to that only for ties.
- **Space:** O(c) for c characters in all the different searches.

## Edge cases and easy mistakes

- **The empty prefix** matches everything. That is why the root is updated too.
- **Return a copy** of `best`. Otherwise the caller could change the stored list.
- **This trick only works because counts never fall.** If searches could be removed, a search outside the best three might have to come back.
- **A prefix that leads nowhere** gives an empty list, and `suggest` must not create new nodes.

## Other approaches

- **A trie without stored results:** walk to the node, collect everything below it and pick the best three. Recording is simpler, but short prefixes get slow.
- **A dictionary from prefix to best three:** the same idea without nodes, and more memory for the repeated prefixes.
- **A sorted list with `bisect`** finds all the searches with a prefix quickly, but not the most frequent ones.
