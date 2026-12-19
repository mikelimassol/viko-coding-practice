"""Slow but obviously correct. It must time out on the large cases."""


def spreading_outage(grid):
    grid = [list(line) for line in grid]
    minutes = 0
    while True:
        failing = []
        for row in range(len(grid)):
            for column in range(len(grid[0])):
                if grid[row][column] == "o" and near_failed(grid, row, column):
                    failing.append((row, column))
        if not failing:
            return [minutes, sum(line.count("o") for line in grid)]
        for row, column in failing:
            grid[row][column] = "x"
        minutes += 1


def near_failed(grid, row, column):
    for down, right in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if 0 <= row + down < len(grid) and 0 <= column + right < len(grid[0]):
            if grid[row + down][column + right] == "x":
                return True
    return False
