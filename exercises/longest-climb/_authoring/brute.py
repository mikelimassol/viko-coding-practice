"""Slow but obviously correct. It must time out on the large cases."""


def longest_climb(heights, reach):
    return max(
        climb(heights, reach, row, column)
        for row in range(len(heights))
        for column in range(len(heights[0]))
    )


def climb(heights, reach, row, column):
    longest = 1
    for r, c in (
        (row - 1, column),
        (row + 1, column),
        (row, column - 1),
        (row, column + 1),
    ):
        if 0 <= r < len(heights) and 0 <= c < len(heights[0]):
            if 0 < heights[r][c] - heights[row][column] <= reach:
                longest = max(longest, 1 + climb(heights, reach, r, c))
    return longest
