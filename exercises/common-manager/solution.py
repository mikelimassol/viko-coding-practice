# Time O(n), space O(depth).
def common_manager(boss, first, second):
    wanted = {first, second}
    manager = None

    def count_wanted(node):
        # How many of the wanted people are in this part of the chart.
        nonlocal manager
        if node is None:
            return 0
        below = count_wanted(node.left) + count_wanted(node.right)
        # Lower nodes are finished earlier, so the first match is the lowest.
        if below == len(wanted) and manager is None:
            manager = node.val
        return below + (node.val in wanted)

    count_wanted(boss)
    return manager
