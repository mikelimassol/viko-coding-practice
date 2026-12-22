def dry_run(text):
    answer = transpose(text)

    def grid(label, rows, tone="blue"):
        width = max(map(len, rows))
        return draw.grid(label, [[draw.cell(row[i] if i < len(row) and row[i] != " " else "·", tone if i < len(row) and row[i] != " " else "grey") for i in range(width)] for row in rows])

    own = "SUN\nAT\nTEAM"
    lines = own.splitlines()
    filled = [line.ljust(4) for line in lines]
    result = transpose(own)
    this = [draw.text("The text is empty, so nothing comes out.")] if not text else [grid("One line", text.splitlines()), grid("Turned: one line for each column", answer.splitlines(), "green")]
    return answer, [
        draw.idea(
            "Rows become columns: the first letters of all the lines make the first new line, the second letters the next one, and so on. `zip(*rows)` does just that.",
            "The difficult part is **lines of different length**. `zip` stops at the shortest one, so all of them are filled up with spaces first. At the end, these spaces have to go again, but the ones that were in the text must stay. So the real spaces are turned into `_` for the time being.",
        ),
        draw.section("1. This sample", *this, draw.code(f"return {answer!r}"), code="rows = [row.replace(' ', '_') for row in lines.splitlines()]"),
        draw.section(
            "2. A larger example of our own",
            grid("Filled up to the longest line (a dot is a space)", filled),
            grid("Turned", ["".join(column) for column in zip(*filled, strict=True)], "green"),
            draw.text("Spaces at the end of a new line are cut off by `rstrip`. The ones in front of a letter have to stay, or the letter would be in the wrong column."),
            draw.code(f"return {result!r}"),
            code=draw.block("rows = [row.ljust(len(max(rows, key=len))) for row in rows]", "rows = [row.rstrip().replace('_', ' ') for row in rows]"),
        ),
        draw.cost("O(r × c)", "`r` is the number of lines and `c` the length of the longest one. Every place is copied a few times. The code looks for the longest line again for each line, which adds r × r small steps.", "O(r × c)", "The lines with all the spaces."),
        draw.remember(
            "**Rows to columns → `zip(*rows)`.**",
            "**Different lengths: fill up first** (`ljust`), or use `zip_longest`.",
            "**A stand-in such as `_` is a small trap:** a real `_` in the text would come back as a space.",
        ),
    ]
