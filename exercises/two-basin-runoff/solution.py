# Time O(squares), space O(squares).
def two_basin_runoff(heights):
    rows, columns = len(heights), len(heights[0])
    river = climb(heights, [(row, 0) for row in range(rows)])
    canal = climb(heights, [(row, columns - 1) for row in range(rows)])
    both = len(river & canal)
    neither = rows * columns - len(river | canal)
    return [len(river) - both, len(canal) - both, both, neither]


def climb(heights, edge):
    # Go against the water: from the edge to every square that isn't lower.
    reached = set(edge)
    waiting = list(edge)
    while waiting:
        row, column = waiting.pop()
        for square in (
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1),
        ):
            if square in reached:
                continue
            if not (0 <= square[0] < len(heights) and 0 <= square[1] < len(heights[0])):
                continue
            if heights[square[0]][square[1]] >= heights[row][column]:
                reached.add(square)
                waiting.append(square)
    return reached
