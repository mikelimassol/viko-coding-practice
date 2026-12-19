"""Slow but obviously correct. It must time out on the large cases."""


def org_chart_levels(boss):
    levels = []
    for depth in range(height(boss)):
        found = []
        collect(boss, depth, found)
        levels.append([number for number in found if number != 0])
    return levels


def height(node):
    if node is None:
        return 0
    return 1 + max(height(node.left), height(node.right))


def collect(node, depth, found):
    if node is None:
        return
    if depth == 0:
        found.append(node.val)
    collect(node.left, depth - 1, found)
    collect(node.right, depth - 1, found)
