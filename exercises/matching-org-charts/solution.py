# Time O(n), space O(depth).
def matching_org_charts(old, new):
    if old is None and new is None:
        return 0
    if old is None:
        return (
            1
            + matching_org_charts(None, new.left)
            + matching_org_charts(None, new.right)
        )
    if new is None:
        # It doesn't matter which of the two charts is the empty one.
        return matching_org_charts(None, old)
    return (
        (old.val != new.val)
        + matching_org_charts(old.left, new.left)
        + matching_org_charts(old.right, new.right)
    )
