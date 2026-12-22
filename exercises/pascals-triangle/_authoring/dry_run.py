def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    count = int(script[0]["run"].split("(")[1].rstrip(")"))
    own = 5
    result, notes = trace(lambda: rows(own + 2), "return [previous_row] + rows(row_count - 1, new_row)", see=lambda now: (list(now.previous_row), list(now.temp_row), list(now.new_row)))
    figures = []
    for previous, padded, new in notes[1:own]:
        figures.append(
            draw.grid(
                f"From {previous} to the next row",
                [draw.cells(padded, "blue"), draw.cells(padded[::-1], "blue"), draw.cells(new, "green")],
            )
        )
    this = "No rows are wanted, so the list is empty." if count == 0 else "One row: just the 1 at the top."
    return answer, [
        draw.idea(
            "In Pascal's triangle, each number is the **sum of the two above it**. At the edges, one of the two is missing and counts as 0.",
            "There is a neat way to add up all the pairs at once: put a 0 at the end of the row, write the same thing backwards below it, and add the two lines. It works because each row is the same from both sides.",
        ),
        draw.section("1. This sample", draw.text(this), draw.code(f"return {answer[0]}"), code="elif row_count == 0:\n    return []"),
        draw.section(
            f"2. A larger example of our own: {own + 2} rows",
            *figures,
            draw.legend(blue="The row with a 0, and the same backwards", green="The sum: the next row"),
            draw.grid("The whole triangle", [draw.cells(row, "plain") for row in result]),
            draw.text("The function makes one row and calls itself for the others, with one row less to go. This is called **recursion**. It stops when no rows are left."),
            code=draw.block("temp_row = previous_row + [0]", "return [previous_row] + rows(row_count - 1, new_row)"),
        ),
        draw.cost("O(n²)", "`n` is the number of rows. The rows have 1, 2, 3 … n numbers, and together that is about n² / 2. Joining the lists in every call copies the rows below, which takes about n² steps too.", "O(n²)", "All the numbers of the triangle are in the answer."),
        draw.remember(
            "**Each row comes from the one before.** That is the simplest kind of dynamic programming.",
            "**A 0 at the edge** saves special cases.",
            "**`previous_row=[1]` is a list as a default value.** That is only safe because it is never changed.",
        ),
    ]
