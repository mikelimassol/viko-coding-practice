"""Slow but obviously correct. It must time out on the large cases."""


def outage_grid(grid):
    result = [list(line) for line in grid]
    for row in range(len(grid)):
        for column in range(len(grid[0])):
            if grid[row][column] == "x":
                for down, right in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    r, c = row, column
                    while (
                        0 <= r < len(grid)
                        and 0 <= c < len(grid[0])
                        and grid[r][c] != "#"
                    ):
                        result[r][c] = "x"
                        r += down
                        c += right
    return ["".join(line) for line in result]
