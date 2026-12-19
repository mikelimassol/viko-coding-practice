# Time O(n), space O(depth).
def catalog_order_check(catalog):
    return fits(catalog, None, None)


def fits(node, lowest, limit):
    # Every number here must be at least lowest, and below limit.
    if node is None:
        return True
    if lowest is not None and node.val < lowest:
        return False
    if limit is not None and node.val >= limit:
        return False
    return fits(node.left, lowest, node.val) and fits(node.right, node.val, limit)
