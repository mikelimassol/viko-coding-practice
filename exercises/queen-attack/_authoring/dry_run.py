def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    numbers = [int(sign) for sign in script[0]["run"] if sign.isdigit()]
    one, two = Queen(*numbers[:2]), Queen(*numbers[2:])
    down, across = abs(one.row - two.row), abs(one.column - two.column)

    def cell(row, column):
        if (row, column) in ((one.row, one.column), (two.row, two.column)):
            return draw.cell("Q", "amber" if (row, column) == (one.row, one.column) else "green" if answer[0] else "red")
        seen = row == one.row or column == one.column or abs(row - one.row) == abs(column - one.column)
        return draw.cell("·", "blue" if seen else "grey")

    return answer, [
        draw.idea(
            "A queen can go any distance along her row, her column and both diagonals. So can she reach the other one? Instead of walking along all the lines, look at the **distances**.",
            "If the distance between the rows is 0, both stand in the same row. If the one between the columns is 0, in the same column. And on a diagonal, each step goes one row and one column further, so there **both distances are the same**.",
        ),
        draw.section(
            "1. Compare the distances",
            draw.grid("The board: the first queen and all that she can reach", [[cell(row, column) for column in range(8)] for row in range(8)]),
            draw.legend(amber="The first queen", blue="What she can reach", **({"green": "The other one, within reach"} if answer[0] else {"red": "The other one, out of reach"})),
            draw.table(["", "First", "Second", "Distance"], [["Row", one.row, two.row, down], ["Column", one.column, two.column, across]]),
            draw.text("One distance is 0, so they stand in the same line." if 0 in (down, across) else "Both distances are the same, so they are on a diagonal." if down == across else f"No distance is 0, and {down} and {across} are different. So she can't get there."),
            draw.code(f"return {answer[0]}"),
            code=draw.block("def can_attack(self, another_queen):"),
        ),
        draw.cost("O(1)", "There are always the same few comparisons.", "O(1)", "Only two distances are worked out."),
        draw.remember(
            "**Same diagonal → the distances of rows and columns are the same.**",
            "**`abs` makes the direction unimportant.**",
            "**Check the values when the object is made.** Then all other methods can rely on them.",
        ),
    ]
