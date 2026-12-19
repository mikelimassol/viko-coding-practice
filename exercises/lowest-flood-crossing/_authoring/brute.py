"""Slow but obviously correct. It must time out on the large cases."""


def lowest_flood_crossing(depths):
    for deepest in sorted({depth for line in depths for depth in line}):
        squares = crossing(depths, deepest)
        if squares is not None:
            return [deepest, squares]


def crossing(depths, deepest):
    current = {(row, 0) for row in range(len(depths)) if depths[row][0] <= deepest}
    seen = set(current)
    squares = 1
    while current:
        if any(column == len(depths[0]) - 1 for _, column in current):
            return squares
        following = set()
        for row, column in current:
            for r, c in (
                (row - 1, column),
                (row + 1, column),
                (row, column - 1),
                (row, column + 1),
            ):
                if 0 <= r < len(depths) and 0 <= c < len(depths[0]):
                    if (r, c) not in seen and depths[r][c] <= deepest:
                        seen.add((r, c))
                        following.add((r, c))
        current = following
        squares += 1
    return None
