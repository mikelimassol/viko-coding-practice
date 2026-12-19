"""Slow but obviously correct. It must time out on the large cases."""


def common_manager(boss, first, second):
    lowest = None
    level = [boss]
    while level:
        for node in level:
            below = numbers(node.left) + numbers(node.right)
            if first in below and second in below:
                lowest = node.val
        level = [
            child for node in level for child in (node.left, node.right) if child
        ]
    return lowest


def numbers(node):
    found = []
    waiting = [node]
    while waiting:
        node = waiting.pop()
        if node is not None:
            found.append(node.val)
            waiting += [node.left, node.right]
    return found
