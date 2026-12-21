## Idea

Every node has smaller or equal values on its left and larger ones on its right. So each comparison shows which way to go. Reading the tree in the order "left, node, right" gives the values sorted.

## How the code works

1. `add` starts at the root and goes left for a value that is smaller or equal, and right for a larger one.
2. When there is no child on that side, the new node goes there.
3. `_inorder_traverse` visits the left part, then the node, then the right part.
4. `sorted_data` collects the values in this order, and `data` returns the root.

## Why it is correct

A new value follows the rule at every node that it passes, so the rule still holds for the whole tree afterwards. Reading in order gives everything on the left first, which is at most as large as the node, and everything on the right last. This is true at every node, so the whole list is sorted.

## Complexity

- **Time:** O(h) to add a value to a tree of height h. That is about O(log n) for values in random order, and O(n) when they arrive sorted. Reading all the values is O(n).
- **Space:** O(n).

## Edge cases and easy mistakes

- **Equal values** go to the left here, as the tests expect. What matters is to always use the same side.
- **An empty tree:** the first value becomes the root.
- **Sorted input** gives a tree that is just a chain. Then each step goes one level deeper, and reading it with recursion can reach Python's limit.

## Other approaches

- **Recursive `add`:** shorter, with the same steps.
- **`bisect.insort` into a list** keeps the values sorted with very little code. Adding moves entries, so it is O(n).
- **Balanced trees** (AVL, red-black) turn parts of the tree to keep it low, so that adding is always O(log n).
