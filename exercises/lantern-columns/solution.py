from collections import defaultdict


# Time O(lanterns), space O(lanterns).
def lantern_columns(top):
    columns = defaultdict(list)
    # Level by level, and from left to right, so each column fills up in its order.
    level = [(top, 0)] if top else []
    while level:
        below = []
        for lantern, column in level:
            columns[column].append(lantern.val)
            if lantern.left:
                below.append((lantern.left, column - 1))
            if lantern.right:
                below.append((lantern.right, column + 1))
        level = below
    # Every column between the first and the last has a lantern.
    return [columns[column] for column in sorted(columns)]
