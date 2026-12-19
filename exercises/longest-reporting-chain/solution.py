# Time O(n), space O(depth).
def longest_reporting_chain(boss):
    longest = 0

    def levels(node):
        # How many levels this part of the chart has.
        nonlocal longest
        if node is None:
            return 0
        left = levels(node.left)
        right = levels(node.right)
        # The longest chain whose highest person is this one.
        longest = max(longest, left + 1 + right)
        return 1 + max(left, right)

    levels(boss)
    return longest
