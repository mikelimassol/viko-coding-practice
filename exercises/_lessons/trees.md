## When to use it

When the data is a hierarchy: each node has a value and up to two children. Most answers come from one of two walks. Depth-first search (recursion) answers "what does each subtree say?". Breadth-first search (a queue) answers "what is on each level?".

## How to spot it

- The input is a `TreeNode`, shown as `tree [1, None, 2]`.
- Depth, diameter, a path, a common ancestor: combine the answers of the two children.
- Levels, rows or the nearest node: go level by level.
- A binary search tree: everything on the left is smaller, everything on the right larger.

## Template

```python
from collections import deque

def depth(node):
    if node is None:
        return 0
    return 1 + max(depth(node.left), depth(node.right))

def levels(root):
    rows, queue = [], deque([root] if root else [])
    while queue:
        rows.append([node.val for node in queue])
        for _ in range(len(queue)):
            node = queue.popleft()
            queue.extend(child for child in (node.left, node.right) if child)
    return rows
```

When a recursive call must return one thing to its parent but also update a best answer, keep the best answer in a variable outside the helper (`nonlocal`).

## Common mistakes

- Forgetting the `None` case at the start of the recursion.
- Checking a BST only against a node's direct children: every node must fit the range set by all its ancestors.
- Very deep trees hitting Python's recursion limit. Use an explicit stack when the depth can reach thousands.
- Mixing up "the longest path through this node" with "the longest path down from this node".
