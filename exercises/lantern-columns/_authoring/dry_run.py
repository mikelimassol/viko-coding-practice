def dry_run(top):
    column_of, figures, tones = {id(top): 0}, [], ["blue", "green", "amber", "red", "plain"]

    def see(now):
        for lantern, column in now.level:
            column_of[id(lantern)] = column
        if now.level:
            level = [lantern for lantern, _ in now.level]
            names = ", ".join(f"{lantern.val} in column {column}" for lantern, column in now.level)
            figures.append((names, level))

    answer, _ = trace(lambda: lantern_columns(top), "while level:", see=see)
    lowest = min(column_of.values())
    columns, pictures, seen = {}, [], set()
    for names, level in figures:
        seen |= {id(lantern) for lantern in level}
        now = set(seen)
        for lantern in level:
            columns.setdefault(column_of[id(lantern)], []).append(lantern.val)
        pictures.append(
            draw_tree(
                f"This level: {names}",
                top,
                lambda node: draw.cell(node.val, tones[(column_of[id(node)] - lowest) % 5] if id(node) in now else "grey", note=f"col {column_of[id(node)]}" if id(node) in now else ""),
            )
        )
        pictures.append(draw.code(f"columns = {dict(columns)}"))
    order = sorted(columns)
    return answer, [
        draw.idea(
            "Give each lantern a **column number**. The top one hangs in column 0. A lantern on the left is one column less, one on the right is one more. Lanterns with the same number hang below each other.",
            "In each column, we want the lanterns from top to bottom. So go through the tree **level by level**. This is called *breadth-first*. Then each column fills up in the right order by itself.",
        ),
        draw.section(
            "1. Go down level by level",
            *pictures,
            draw.text("Each colour is one column. Grey lanterns are still to come."),
            code=draw.block("while level:"),
        ),
        draw.section(
            "2. Read the columns from left to right",
            draw.table(["Column", "Lanterns"], [[column, str(columns[column])] for column in order]),
            draw.code(f"return {answer}"),
            code="return [columns[column] for column in sorted(columns)]",
        ),
        draw.cost("O(n log n)", "`n` is the number of lanterns. Each is visited once, which is `O(n)`. Sorting the column numbers comes on top, but there are usually far fewer columns than lanterns, so it hardly counts.", "O(n)", "Every lantern is stored in one column."),
        draw.remember(
            "**Number the columns: left is −1, right is +1.**",
            "**Level by level keeps the order from top to bottom.** Going deep first would mix it up.",
            "**`defaultdict(list)`** starts a new column by itself.",
        ),
    ]
