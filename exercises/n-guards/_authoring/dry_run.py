def dry_run(hall):
    size, stack, steps, found = len(hall), [], [], []

    def see(now):
        if now.line == "return 1":
            found.append(list(stack))
            return
        if now.function != "ways":
            return
        del stack[now.row :]
        steps.append((list(stack), now.column))
        stack.append(now.column)

    answer, _ = trace(lambda: n_guards(hall), "total += ways(row + 1)", "return 1", see=see)
    ways = [tuple(way) for way in found]
    boxes = []
    for before, column in steps:
        way = (*before, column)
        alive = any(other[: len(way)] == way for other in ways)
        dead = not any((*earlier,) == way for earlier, _ in steps) and len(way) < size
        boxes.append((before, draw.cell(column, "green" if alive else "red" if dead else "blue", note=f"row {len(before)}")))
    boards = [
        draw.grid(
            f"Way {number}",
            [[draw.cell("G" if way[row] == column else "#" if hall[row][column] == "#" else "·", "green" if way[row] == column else "grey") for column in range(size)] for row in range(size)],
        )
        for number, way in enumerate(found, start=1)
    ]
    one = (1, 2)
    lines = [[draw.cell("G" if (row, column) == one else "x" if row == one[0] or column == one[1] or row - column == one[0] - one[1] or row + column == sum(one) else "·", "blue" if (row, column) == one else "red" if row == one[0] or column == one[1] or row - column == one[0] - one[1] or row + column == sum(one) else "grey") for column in range(size)] for row in range(size)]
    return answer, [
        draw.idea(
            "Two guards may not see each other: not along a row, a column or a diagonal. So each row gets **exactly one** guard. Go down row by row, and try every column.",
            "As soon as no column is left in a row, the guards above are wrong. Take the last one away and try the next place. This is called **backtracking**.",
            "To see quickly whether a place is free, remember the columns and diagonals in use. On a diagonal that goes down to the right, `row - column` is always the same. On one that goes down to the left, `row + column` is.",
        ),
        draw.section(
            "1. What one guard sees",
            draw.grid(f"A guard in row {one[0]}, column {one[1]}", lines),
            draw.text(f"Its diagonals have the numbers {one[0]} - {one[1]} = {one[0] - one[1]} and {one[0]} + {one[1]} = {sum(one)}."),
            code='if (\n    hall[row][column] == "#"\n    or column in columns\n    or row - column in falling\n    or row + column in rising\n):\n    continue',
        ),
        draw.section(
            "2. Try the places row by row",
            draw_choices("The numbers are columns. Each step down is the next row", boxes),
            draw.legend(green="Leads to a solution", blue="Goes on, but fails later", red="No free place in the next row"),
            code=draw.block("columns.add(column)", "rising.remove(row + column)"),
        ),
        draw.section("3. The ways that work", *boards, draw.code(f"return {answer}"), code="if row == size:\n    return 1"),
        draw.cost("O(n!)", "`n` is the number of rows. The first row has `n` places, the next at most `n - 1`, and so on: n × (n - 1) × … × 1. Going back early saves a large part of it.", "O(n)", "Three sets with one entry for each guard."),
        draw.remember(
            "**One guard for each row,** and only the column is left to choose.",
            "**Diagonals: `row - column` and `row + column`.**",
            "**Whatever you add before the call, remove after it.**",
        ),
    ]
