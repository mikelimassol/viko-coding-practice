# Time O(squares * log(squares)), space O(squares).
def longest_climb(heights, reach):
    squares = [
        (height, row, column)
        for row, line in enumerate(heights)
        for column, height in enumerate(line)
    ]
    squares.sort()
    # longest[row][column] is the longest tour that ends there. From low to high, so
    # the tours to all lower squares are known already.
    longest = [[1] * len(line) for line in heights]
    for height, row, column in squares:
        for r, c in (
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1),
        ):
            if 0 <= r < len(heights) and 0 <= c < len(heights[0]):
                if height - reach <= heights[r][c] < height:
                    longest[row][column] = max(longest[row][column], longest[r][c] + 1)
    return max(max(line) for line in longest)
