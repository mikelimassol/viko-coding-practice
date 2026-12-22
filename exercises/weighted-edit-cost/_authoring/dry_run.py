def dry_run(old, new, insert, delete, replace):
    lines = [trace(lambda: weighted_edit_cost(old[:count], new, insert, delete, replace), "return costs[-1]", see=lambda now: list(now.costs))[1][0] for count in range(len(old) + 1)]
    row, column, path, steps = len(old), len(new), [(len(old), len(new))], []
    while row or column:
        here = lines[row][column]
        if row and column and here == lines[row - 1][column - 1] + (0 if old[row - 1] == new[column - 1] else replace):
            same = old[row - 1] == new[column - 1]
            steps.append([f"keep {old[row - 1]}" if same else f"replace {old[row - 1]} with {new[column - 1]}", 0 if same else replace])
            row, column = row - 1, column - 1
        elif row and here == lines[row - 1][column] + delete:
            steps.append([f"delete {old[row - 1]}", delete])
            row -= 1
        else:
            steps.append([f"insert {new[column - 1]}", insert])
            column -= 1
        path.append((row, column))
    steps.reverse()
    answer = weighted_edit_cost(old, new, insert, delete, replace)
    grid = [[draw.cell(""), draw.cell("–"), *draw.cells(new, "plain")]]
    for number, line in enumerate(lines):
        grid.append([draw.cell(old[number - 1] if number else "–"), *[draw.cell(value, "green" if (number, i) in path else "grey") for i, value in enumerate(line)]])
    a, b = lines[-2][-2] + (0 if old[-1] == new[-1] else replace), lines[-2][-1] + delete
    c = lines[-1][-2] + insert
    return answer, [
        draw.idea(
            f"We want to turn {old!r} into {new!r} as cheaply as possible. An insertion costs {insert}, a deletion {delete} and a replacement {replace}. Keeping a letter is free.",
            "Look at the **last letters**. There are only three ways to finish: keep or replace the last letter, delete it, or insert one. Before that, something smaller had to be turned into something smaller, and we know its cost already. So fill in a table with **every beginning of the old word and every beginning of the new one**. This is **dynamic programming**.",
        ),
        draw.section(
            "1. The first line: only insertions",
            draw.row("From nothing", draw.cells(lines[0], "blue", {i: new[:i] or "nothing" for i in range(len(new) + 1)})),
            code="costs = [insert * length for length in range(len(new) + 1)]",
        ),
        draw.section(
            "2. Letter by letter",
            draw.grid("The costs: the old word on the left, the new one on top", grid),
            draw.table(
                ["The last box", "Cost"],
                [
                    [f"{'keep' if old[-1] == new[-1] else 'replace'}: from the corner", f"{lines[-2][-2]} + {0 if old[-1] == new[-1] else replace} = {a}"],
                    ["delete: from above", f"{lines[-2][-1]} + {delete} = {b}"],
                    ["insert: from the left", f"{lines[-1][-2]} + {insert} = {c}"],
                ],
            ),
            draw.text(f"The cheapest is {min(a, b, c)}. All the other boxes are worked out in the same way. The green ones are one cheapest way."),
            code=draw.block("for letter in old:"),
        ),
        draw.section("3. The answer", draw.table(["Step", "Cost"], steps), draw.text(f"Together {answer}. The code gives only the cost."), draw.code(f"return {answer}"), code="return costs[-1]"),
        draw.cost("O(a × b)", "`a` and `b` are the lengths of the two words. Each box of the table is worked out once from three others.", "O(b)", "Only two lines of the table are kept."),
        draw.remember(
            "**Turn one text into another → the edit distance table.**",
            "**Corner: keep or replace. Above: delete. Left: insert.**",
            "**A replacement can cost more than a deletion and an insertion together.** `min` finds that by itself.",
        ),
    ]
