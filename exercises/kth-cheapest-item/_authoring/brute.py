"""Slow but obviously correct. It must time out on the large cases."""


def kth_cheapest_item(prices, ranks):
    found = []
    for rank in ranks:
        values = []
        collect(prices, values)
        values.sort()
        found.append(values[rank - 1] if rank <= len(values) else None)
    return found


def collect(node, values):
    if node is not None:
        values.append(node.val)
        collect(node.left, values)
        collect(node.right, values)
