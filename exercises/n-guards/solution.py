# Time O(n!) at worst, but a way is given up at the first conflict. Space O(n).
def n_guards(hall):
    size = len(hall)
    columns = set()
    # On a diagonal, row + column or row - column stays the same.
    falling = set()
    rising = set()

    def ways(row):
        # In how many ways this row and the ones below can be filled.
        if row == size:
            return 1
        total = 0
        for column in range(size):
            if (
                hall[row][column] == "#"
                or column in columns
                or row - column in falling
                or row + column in rising
            ):
                continue
            columns.add(column)
            falling.add(row - column)
            rising.add(row + column)
            total += ways(row + 1)
            columns.remove(column)
            falling.remove(row - column)
            rising.remove(row + column)
        return total

    return ways(0)
