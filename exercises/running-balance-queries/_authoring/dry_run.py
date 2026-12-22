def dry_run(changes, periods):
    answer = running_balance_queries(changes, periods)
    days = len(changes)
    totals = [0]
    for change in changes:
        totals.append(totals[-1] + change)
    build = [
        draw.row(
            f"Day {day}: {totals[day - 1]} {'+' if change >= 0 else '-'} {abs(change)} = {totals[day]}",
            draw.cells(totals[: day + 1], "grey", {i: f"[{i}]" for i in range(day + 1)}, blue=[day - 1], green=[day]),
        )
        for day, change in enumerate(changes, start=1)
    ]
    ask = []
    for (first, last), result in zip(periods, answer):
        high, low = min(last, days), min(first - 1, days)
        late = f" There is no day {last}, so take the last total." if last > days else ""
        ask.append(
            draw.row(
                f"Days {first} to {last}: the total up to day {high} minus the total before day {first}.{late}",
                draw.cells(totals, "grey", {high: f"[{high}]", **({low: f"[{low}]"} if low != high else {})}, green=[high], red=[low] if low != high else []),
                result=f"{totals[high]} - {totals[low]} = {result}".replace("- -", "+ "),
            )
        )
    return answer, [
        draw.idea(
            "Every question asks for the sum of some days in a row. Adding them up each time is slow if there are many questions about long periods.",
            "Instead, add up **once**: `totals[d]` is the change over the first `d` days. This is called a **prefix sum**. The change from day 2 to day 3 is then the total after day 3, minus what was already there after day 1. One subtraction, however long the period.",
        ),
        draw.section(
            "1. Build the totals",
            draw.row("Before the first day", draw.cells([0], "green", {0: "[0]"})),
            *build,
            draw.legend(green="New total", blue="The total before it"),
            code=draw.block("for change in changes:"),
        ),
        draw.section(
            "2. Answer each question with one subtraction",
            *ask,
            draw.legend(green="Up to the last day", red="Before the first day"),
            draw.text("`min(..., days)` keeps the position inside the list when a period goes on after the last day."),
            code=draw.block("return ["),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(d + p)", "`d` is the number of days and `p` the number of periods. The totals take one pass, and each question takes one step. Adding up every period again would be `O(d × p)`.", "O(d)", "There is one total for each day, and the 0 in front."),
        draw.remember(
            "**Many questions about sums of neighbours? Prefix sums.**",
            "**Sum from a to b = `totals[b] - totals[a - 1]`.**",
            "**The 0 at the front** makes periods that start on day 1 work without a special case.",
        ),
    ]
