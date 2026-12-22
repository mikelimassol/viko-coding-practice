def dry_run(garden):
    answer = annotate(garden)
    own = ["  *", "*  ", "   "]
    result = annotate(own)
    row, column = 1, 1
    near = [(r, c) for r in range(3) for c in range(3) if (r, c) != (row, column)]

    def cell(r, c, sign, tone):
        return draw.cell(sign if sign != " " else "·", "amber" if own[r][c] == "*" else tone)

    before = [[cell(r, c, own[r][c], "green" if (r, c) == (row, column) else "blue") for c in range(3)] for r in range(3)]
    after = [[cell(r, c, result[r][c], "green" if result[r][c] != " " else "grey") for c in range(3)] for r in range(3)]
    corner = [[cell(r, c, own[r][c], "green" if (r, c) == (2, 2) else "blue" if r >= 1 and c >= 1 else "grey") for c in range(3)] for r in range(3)]
    this = "The garden has no rows at all, so the answer is an empty list." if not garden else "There is one row, but it is empty. So there is nothing to count."
    return answer, [
        draw.idea(
            "For every empty square, count the flowers around it: up to **eight neighbours**, the corners included. If there are none, the square stays empty.",
            "In each of the three lines, the neighbours stand next to each other. So cut out a piece of the line and let Python count the `*` in it.",
        ),
        draw.section("1. This sample", draw.text(this), draw.code(f"return {answer}"), code="if not garden:\n    return []"),
        draw.section(
            "2. A larger example of our own",
            draw.grid("The square in the middle: count in the line itself, above and below. It gets a 2", before),
            draw.grid("In the corner, there are fewer neighbours. No flower is among them, so it stays empty", corner),
            draw.grid("The result", after),
            draw.legend(green="The square we count for, or its number", blue="Its neighbours", amber="A flower"),
            draw.text("`low` and `high` make sure that the piece doesn't begin before the line. A slice that goes past the end is no problem in Python. The two `if` lines skip a line above the first and below the last one."),
            code=draw.block("low = max(index2 - 1, 0)", "board[index1][index2] = str(counts)"),
        ),
        draw.cost("O(n)", "`n` is the number of squares. For each one, at most 9 squares are looked at, and that number never changes.", "O(n)", "The new garden. The old one stays as it is, so new numbers don't disturb the counting."),
        draw.remember(
            "**Count the neighbours → be careful at the borders.** `line[-1]` is no error, but the last square.",
            "**Read from the old board, write into a new one.**",
            "**A slice may go past the end,** but it must not start below 0.",
        ),
    ]
