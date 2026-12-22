def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    matrix = step.names["matrix"]
    call = script[1]["run"]
    kind, index = ("row", int(call.split("(")[1][:-1])) if ".row(" in call else ("column", int(call.split("(")[1][:-1]))
    grid = [[draw.cell(value, "green" if (r if kind == "row" else c) == index - 1 else "blue") for c, value in enumerate(row)] for r, row in enumerate(matrix.rows)]
    turned = [[draw.cell(value, "green" if kind == "column" and r == index - 1 else "blue") for value in column] for r, column in enumerate(matrix.columns)]
    return answer, [
        draw.idea(
            "The matrix comes as text: a new line for each row, and spaces between the numbers. So cut it twice, first into lines and then into numbers.",
            "The rows are ready then. The columns are the **first numbers of all rows, the second numbers of all rows**, and so on. `zip(*rows)` gives exactly that. Do it once at the start, and each question is just a look into a list.",
        ),
        draw.section("1. Cut the text into rows", draw.grid("rows", grid), code="self.rows = [[int(number) for number in row.split()]"),
        draw.section(
            "2. Turn rows into columns",
            draw.grid("columns: each line is one column", turned),
            draw.text("The star hands over each row as an argument of its own. `zip` then takes one number from each of them at a time."),
            code="self.columns = [list(tup) for tup in zip(*self.rows)]",
        ),
        draw.section(
            f"3. {call}",
            draw.text(f"People count from 1, but a list counts from 0. So {kind} {index} is at the index {index - 1}."),
            draw.code(f"return {answer[0]}"),
            code=draw.block(f"def {kind}(self, index):"),
        ),
        draw.cost("O(n)", "`n` is the number of values. Reading the text and turning it take one step for each. After that, every question takes only one step.", "O(n)", "All the values are stored twice, as rows and as columns."),
        draw.remember(
            "**Rows to columns → `zip(*rows)`.**",
            "**Prepare once, answer often.** That is good when there are many questions.",
            "**Watch out for counting from 1.** An index of 0 would quietly give the last row.",
        ),
    ]
