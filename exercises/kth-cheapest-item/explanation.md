## Idea

In this tree, cheaper items are on the left. Reading it in the order "left, node, right" gives all the prices from low to high. Do that once, and every rank is just a position in the list.

## How the code works

1. `waiting` is a stack of nodes whose left part is being visited.
2. The inner loop goes left as far as it can, and puts every node on the stack.
3. The node on top is the next cheapest. Its price is stored, and the walk goes on with its right part.
4. When the stack is empty and there is no node left, everything has been read.
5. For each rank, the price at `rank - 1` is returned, or `None` if there are too few.

## Why it is correct

When a node is taken off the stack, everything to its left has been read, and everything to its right comes next. So the prices come out sorted, with equal prices one after the other, each counted separately.

## Complexity

- **Time:** O(n + r) for n items and r ranks.
- **Space:** O(n) for the list.

## Edge cases and easy mistakes

- **Ranks start at 1**, positions at 0. A rank of 0 would give the last item with a negative index.
- **Ranks that are too high** give `None`.
- **A very deep tree** is no problem, because the stack isn't limited like nested calls are.
- **`while waiting` alone** would stop too early: after the root, the stack can be empty while its right part is still to come.

## Other approaches

- **Stop after the highest rank** that is asked for: less work if all the ranks are small.
- **Store the size of each part** in its node: then one walk from the top finds any rank in O(h) for height h. This is the best choice if the tree changes between questions.
- **Collect all the prices and sort them:** O(n log n), and it doesn't use the order of the tree.
