## Idea

In a doubly linked list, every node knows the one before and the one after. With a pointer to both ends, adding and removing at either end only means changing a few links.

## How the code works

1. The list stores `head`, `tail` and `length`.
2. `push` and `unshift` create a node and link it to the old end. In an empty list, the new node is both head and tail.
3. `pop` and `shift` take the value, move the end to the neighbour, and cut the link back to the removed node.
4. `delete` looks for the value from the front. It links the neighbours of the node to each other, or moves `head` or `tail` if there is no neighbour.
5. `length` is updated by every method, so `len` is O(1).

## Why it is correct

After every method, three things hold: `head` has nothing before it, `tail` has nothing after it, and each link forwards has its link backwards. Each method changes exactly the links that touch the node which comes or goes, so these rules stay true.

## Complexity

- **Time:** O(1) for `push`, `pop`, `shift`, `unshift` and `len`. `delete` is O(n), because it has to search.
- **Space:** O(n).

## Edge cases and easy mistakes

- **Removing the only node** must empty both `head` and `tail`.
- **Forgetting a link backwards** isn't noticed until somebody walks from the end.
- **`delete` removes only the first** node with the value, and raises an error if there is none.
- **An empty list** raises an `IndexError` for `pop` and `shift`.

## Other approaches

- **Two extra nodes** at the ends that never hold a value (sentinels): every real node then always has two neighbours, and all the special cases disappear. Worth doing, as in an LRU cache.
- **`collections.deque`** offers the same methods at both ends, and is what you would use in real code.
- **A plain list** is O(n) at the front, because everything has to move.
