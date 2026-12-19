"""Slow but obviously correct. It must time out on the large cases."""


def two_basin_runoff(heights):
    river = canal = both = neither = 0
    for row in range(len(heights)):
        for column in range(len(heights[0])):
            columns = {column for _, column in wet_squares(heights, row, column)}
            to_river = 0 in columns
            to_canal = len(heights[0]) - 1 in columns
            river += to_river and not to_canal
            canal += to_canal and not to_river
            both += to_river and to_canal
            neither += not to_river and not to_canal
    return [river, canal, both, neither]


def wet_squares(heights, row, column):
    wet = {(row, column)}
    waiting = [(row, column)]
    while waiting:
        row, column = waiting.pop()
        for r, c in (
            (row - 1, column),
            (row + 1, column),
            (row, column - 1),
            (row, column + 1),
        ):
            if (
                0 <= r < len(heights)
                and 0 <= c < len(heights[0])
                and (r, c) not in wet
                and heights[r][c] <= heights[row][column]
            ):
                wet.add((r, c))
                waiting.append((r, c))
    return wet
