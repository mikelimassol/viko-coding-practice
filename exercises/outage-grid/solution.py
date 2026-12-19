# Time O(rows * columns), space O(rows * columns).
def outage_grid(grid):
    across = [cut_off(line) for line in grid]
    # The same for the columns, as if each of them was a row.
    down = [cut_off(column) for column in zip(*grid, strict=True)]
    return [
        "".join(
            "x" if across[row][column] or down[column][row] else square
            for column, square in enumerate(line)
        )
        for row, line in enumerate(grid)
    ]


def cut_off(line):
    result = []
    for part in "".join(line).split("#"):
        # Between two walls, either all the servers lose their power or none.
        result += ["x" in part] * len(part)
        # The wall after this part. The last part has none, but one too many is fine.
        result.append(False)
    return result
