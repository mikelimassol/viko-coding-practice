"""Slow but obviously correct. It must time out on the large cases."""


def catalog_order_check(catalog):
    for node in nodes(catalog):
        if any(other.val >= node.val for other in nodes(node.left)):
            return False
        if any(other.val < node.val for other in nodes(node.right)):
            return False
    return True


def nodes(root):
    found = []
    waiting = [root]
    while waiting:
        node = waiting.pop()
        if node is not None:
            found.append(node)
            waiting += [node.left, node.right]
    return found
