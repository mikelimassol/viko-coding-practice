"""Slow but obviously correct. It must time out on the large cases."""


def grid_routes(city):
    def drive(row, column):
        if row < 0 or column == len(city[0]) or city[row][column] == "#":
            return 0
        if row == 0 and column == len(city[0]) - 1:
            return 1
        return drive(row - 1, column) + drive(row, column + 1)

    return drive(len(city) - 1, 0)
