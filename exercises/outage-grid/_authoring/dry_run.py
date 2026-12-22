def dry_run(grid):
    answer = outage_grid(grid)
    across = [cut_off(line) for line in grid]
    down = [cut_off(column) for column in zip(*grid, strict=True)]

    def picture(label, off):
        return draw.grid(label, [[draw.cell(square, "grey" if square == "#" else "red" if square == "x" else "amber" if off(row, column) else "plain") for column, square in enumerate(line)] for row, line in enumerate(grid)])

    parts = []
    for row, line in enumerate(grid):
        for part in line.split("#"):
            if part:
                parts.append([f"row {row}", part, "cut off" if "x" in part else "fine"])
    return answer, [
        draw.idea(
            "A broken server cuts off everything in its row and its column, up to the next wall. Going out from every broken server in four directions would look at the same squares again and again.",
            "Better: cut each row at its walls. In one **part between two walls**, either all the servers lose their power, or none. So one look for an `x` is enough for the whole part. Do the same for the columns. A server is off if its row part **or** its column part is.",
        ),
        draw.section(
            "1. The rows",
            draw.table(["Row", "Part", "Result"], parts),
            picture("Cut off along the rows", lambda row, column: across[row][column]),
            code=draw.block("def cut_off(line):"),
        ),
        draw.section(
            "2. The columns",
            picture("Cut off along the columns", lambda row, column: down[column][row]),
            draw.legend(red="Broken", amber="Cut off", grey="A wall", plain="Fine"),
            draw.text("`zip(*grid)` turns columns into rows, so the same function works for both."),
            code="down = [cut_off(column) for column in zip(*grid, strict=True)]",
        ),
        draw.section(
            "3. Put both together",
            picture("Cut off along a row or a column", lambda row, column: across[row][column] or down[column][row]),
            draw.code(f"return {answer}"),
            code='"x" if across[row][column] or down[column][row] else square',
        ),
        draw.cost("O(r × c)", "`r` is the number of rows and `c` the number of columns. Every square is looked at a fixed number of times, however many servers are broken.", "O(r × c)", "One note for each square and each direction."),
        draw.remember(
            "**Decide for a whole part at once,** not for each square.",
            "**Columns are rows after `zip(*grid)`.** Then one function does both.",
            "**Don't write into the grid while reading it.** A new `x` would cut off more than it should.",
        ),
    ]
