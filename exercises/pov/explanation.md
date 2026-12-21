## Idea

A tree is only a network without loops, and any node can be its root. To make a child the new root, remove it from its parent, and hang what is left of the parent under it. Repeat this step by step until the wanted node is on top.

## How the code works

1. `from_pov` starts with the tree as it is, and keeps a queue of trees that have been turned round.
2. If the root has the right label, the tree is the answer.
3. Otherwise, each child is made the root once: `tree.remove(child.label)` is the rest without the child, and `child.add(...)` hangs it under the child.
4. `visited` prevents going back to a node that was already the root.
5. `path_to` first turns the tree to the starting node. Then it walks down, always into the child that contains the target.

## Why it is correct

Turning a tree to a child changes only which of the two is on top. The connection between them stays, and so do all the others. Every node can be reached over such steps, so if the label exists, it becomes the root at some point. If the queue gets empty, it doesn't exist.

In a tree there is only one way between two nodes, so walking down from the new root gives the path.

## Complexity

- **Time:** at least O(n²) for n nodes, because each step copies the whole tree.
- **Space:** O(n²) in the worst case, for the copies in the queue.

## Edge cases and easy mistakes

- **The label doesn't exist:** both methods must raise a `ValueError`, with different messages.
- **Already the root:** nothing has to change.
- **The order of the children** doesn't matter when comparing, because `__eq__` sorts them.
- **A weak point of this solution:** if the start of the path is already the root, `from_pov` returns the tree itself and not a copy. `path_to` then removes children from the caller's tree with `pop`. A loop over the children, without removing them, avoids that.

## Other approaches

- **Find the path first, then turn only along it:** look for the node with recursion, and on the way back hang each parent under its child. O(n), and the better solution.
- **A dictionary of neighbours:** store for every label whom it is connected to, and build a new tree from any root. O(n), and the idea is very clear. It needs unique labels.
