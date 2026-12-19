# Time O(n), space O(n).
def org_chart_levels(boss):
    levels = []
    level = [boss] if boss is not None else []
    while level:
        levels.append([node.val for node in level if node.val != 0])
        # Vacant positions stay in, because there may be people below them.
        level = [
            child
            for node in level
            for child in (node.left, node.right)
            if child is not None
        ]
    return levels
