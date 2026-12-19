"""The linked list type of exercises whose ``support`` lists ``linked_list``.

It runs in the sandbox, loaded by ``runner/harness.py``. ``MARKER`` names the JSON
form of a list, which ``build`` reads and ``dump`` writes: ``{"$list": [1, 2, 3]}``,
with ``"$cycleAt"`` as the position that the last node points back to, if any.
"""

MARKER = "$list"


class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next


# The harness replaces it with the user's own ListNode, if they define one.
NODE = ListNode


def build(data):
    """Build a linked list.

    Args:
        data: The JSON form of the list.

    Returns:
        The first node, or None for an empty list.
    """
    nodes = [NODE(val) for val in data[MARKER]]
    for node, following in zip(nodes, nodes[1:]):
        node.next = following
    if "$cycleAt" in data:
        nodes[-1].next = nodes[data["$cycleAt"]]
    return nodes[0] if nodes else None


def dump(node):
    """Write a linked list in its JSON form.

    Args:
        node: The first node.

    Returns:
        The JSON form, whose values are still as the user's code left them.
    """
    positions = {}
    nodes = []  # Keeps every node alive, so that no id is used twice.
    while node is not None and id(node) not in positions:
        positions[id(node)] = len(nodes)
        nodes.append(node)
        node = node.next
    data = {MARKER: [visited.val for visited in nodes]}
    if node is not None:
        data["$cycleAt"] = positions[id(node)]
    return data
