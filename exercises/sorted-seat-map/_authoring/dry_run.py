def dry_run(prices, customers):
    answer = sorted_seat_map(prices, customers)
    figures = []
    for (budget, rows), result in zip(customers, answer):
        _, steps = trace(lambda: sorted_seat_map(prices, [[budget, rows]]), "if affordable == 0:")
        counts = [now.affordable for now in steps]
        grid = []
        for r, row in enumerate(prices):
            n = counts[r] if r < len(counts) else 0
            before = len(row) if r == 0 else counts[r - 1] if r - 1 < len(counts) else 0
            tones = ["green" if c < n else "red" if r < len(counts) and c < before else "grey" for c in range(len(row))]
            grid.append([draw.cell(p, t) for p, t in zip(row, tones)])
        figures.append(draw.grid(f"Budget {budget}, the first {rows} row{'s' if rows > 1 else ''}: {' + '.join(map(str, counts))}{f' = {result}' if len(counts) > 1 else ''}", grid))
    return answer, [
        draw.idea(
            "Prices go up from left to right in each row, and also from each row to the next. So the seats somebody can afford are always at the **start** of a row.",
            "**Binary search** finds where they end. And the next row is dearer, so it can't have more affordable seats than the row before. That makes each search shorter.",
        ),
        draw.section(
            "1. Find the border in each row",
            *figures,
            draw.legend(green="Affordable", red="Too expensive, but still in the search", grey="Not looked at"),
            draw.text("`bisect_right(row, budget, 0, affordable)` returns how many prices are at most the budget. *right* means that a price equal to the budget still counts."),
            code=draw.block("for row in prices[:rows]:"),
        ),
        draw.section("2. The answer", draw.text("If a row has no affordable seat, all the later ones have none either, so the loop stops."), draw.code(f"return {answer}")),
        draw.cost("O(c × r log s)", "`c` is the number of customers, `r` the number of rows and `s` the seats in a row. Each row needs one search, and a search halves the row again and again.", "O(1)", "Only counters are kept, besides the answer. (`prices[:rows]` is a short list of the rows, not of the seats.)"),
        draw.remember(
            "**Count what is at most x in a sorted list: `bisect_right`.**",
            "**Use both orders:** rows and columns are sorted, so the border only moves to the left.",
            "**Stop early** when nothing more can come.",
        ),
    ]
