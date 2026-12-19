"""Slow but obviously correct. It must time out on the large cases."""


def longest_reporting_chain(boss):
    if boss is None:
        return 0
    return max(
        levels(boss.left) + 1 + levels(boss.right),
        longest_reporting_chain(boss.left),
        longest_reporting_chain(boss.right),
    )


def levels(node):
    if node is None:
        return 0
    return 1 + max(levels(node.left), levels(node.right))
