def dry_run(prices):
    answer, notes = trace(lambda: longest_rising_trend(prices), "if length == len(ends):", see=lambda now: (now.price, now.length, list(now.ends)))
    figures = []
    for price, length, ends in notes:
        new = length == len(ends)
        after = [*ends[:length], price, *ends[length + 1 :]]
        text = f"Price {price}: longer than all so far, a trend of {length + 1}" if new else f"Price {price}: a trend of {length + 1} can now end at {price}, not {ends[length]}"
        if not ends:
            text = f"Price {price}: the first trend, with 1 day"
        figures.append(draw.row(text, draw.cells(after, "blue", {i: f"{i + 1} day{'s' if i else ''}" for i in range(len(after))}, **{"green" if new else "amber": [length]})))
    return answer, [
        draw.idea(
            "A trend picks days from left to right whose prices never go down. Days may be left out. Which ones should we keep? A trend that ends at a **low** price is better, because more prices can follow.",
            "So remember, for each length, only the **lowest price at which a trend of that length can end**. The list `ends` holds these prices. It is always sorted, so the place for a new price can be found with a **binary search**, which halves the list at each step.",
        ),
        draw.section(
            "1. Put every price in its place",
            draw.row("prices", draw.cells(prices, "plain")),
            *figures,
            draw.legend(green="A longer trend", **({"amber": "A lower end for the same length"} if any(length < len(ends) for _, length, ends in notes) else {})),
            draw.text("`bisect_right` counts how many ends are the same or lower. The price can follow all of those."),
            code=draw.block("for price in prices:"),
        ),
        draw.section("2. The answer", draw.text("The number of ends is the length of the longest trend. The list itself is not the trend: its prices can come from different ones."), draw.code(f"return {answer}"), code="return len(ends)"),
        draw.cost("O(n log n)", "`n` is the number of prices. For each, the binary search takes about `log n` steps. Comparing every pair of days would take O(n²).", "O(n)", "The list of ends can be as long as the prices."),
        draw.remember(
            "**Longest rising sequence → the lowest end for each length,** with binary search.",
            "**`bisect_right` if equal values are allowed,** `bisect_left` if each must be higher.",
            "**Overwriting is no loss.** A longer trend that exists already keeps its length.",
        ),
    ]
