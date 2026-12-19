"""The binary tree type of exercises whose ``support`` lists ``tree``.

It runs in the sandbox, loaded by ``runner/harness.py``. ``MARKER`` names the JSON
form of a tree, which ``build`` reads and ``dump`` writes: ``{"$tree": [1, null, 2]}``,
level by level, with ``null`` for a missing child and none at the end.
"""

from collections import deque

MARKER = "$tree"


class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right


# The harness replaces it with the user's own TreeNode, if they define one.
NODE = TreeNode


def build(data):
    """Build a tree.

    Args:
        data: The JSON form of the tree.

    Returns:
        The root, or None for an empty tree.
    """
    values = iter(data[MARKER])
    root = _node(next(values, None))
    parents = deque([root])
    for left in values:
        parent = parents.popleft()
        parent.left = _node(left)
        parent.right = _node(next(values, None))
        parents.extend(child for child in (parent.left, parent.right) if child)
    return root


def _node(val):
    return None if val is None else NODE(val)


def dump(node):
    """Write a tree in its JSON form.

    Args:
        node: The root.

    Returns:
        The JSON form, whose values are still as the user's code left them, or a
        ``__repr__`` when a node appears twice.
    """
    seen = {}  # Keeps every node alive, so that no id is used twice.
    values = []
    waiting = deque([node])
    while waiting:
        node = waiting.popleft()
        if node is None:
            values.append(None)
            continue
        if id(node) in seen:
            # It may loop for ever, and it is not a tree either way.
            return {"__repr__": "<not a tree: the same node appears twice>"}
        seen[id(node)] = node
        # None would read as a missing child.
        values.append({"__repr__": "None"} if node.val is None else node.val)
        waiting += (node.left, node.right)
    while values[-1] is None:
        values.pop()
    return {MARKER: values}
