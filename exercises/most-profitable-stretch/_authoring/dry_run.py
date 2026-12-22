def dry_run(results):
    answer, notes = trace(
        lambda: most_profitable_stretch(results),
        "if best is None or total > most or (total == most and length < shortest):",
        see=lambda now: (now.day, now.first, now.total, now.best, now.most, now.shortest, now.length),
    )
    figures = []
    for day, first, total, best, most, shortest, length in notes:
        better = best is None or total > most or (total == most and length < shortest)
        fresh = first == day and day > 1
        text = f"Day {day}: " + ("the days before add nothing, so start again. " if fresh else "") + f"total {total}" + (", the best so far" if better else f", the best is still {most}")
        figures.append(draw.row(text, draw.cells(results, "grey", **{"green" if better else "blue": range(first - 1, day)})))
    return answer, [
        draw.idea(
            "Which days in a row give the highest profit? Trying every start and every end would take long. Instead, ask for each day: what is the best stretch that **ends today**?",
            "Either it goes on from yesterday's best stretch, or it starts today. Going on is only worth it if yesterday's total is **above 0**. A total of 0 or less adds nothing, so drop it. The best of all these stretches is the answer. This is known as **Kadane's method**.",
        ),
        draw.section(
            "1. Day by day",
            *figures,
            draw.legend(green="The best so far", blue="The best that ends today", grey="Not in the stretch"),
            code=draw.block("for day, result in enumerate(results, start=1):"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"Days {answer[0]} to {answer[1]}. Days are counted from 1." if answer[0] != answer[1] else f"Only day {answer[0]}. Days are counted from 1."),
            *([draw.text("Every day made a loss, so the smallest loss is the best. That is why `best` starts with `None` and not with a total of 0.")] if max(results) < 0 else []),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(n)", "`n` is the number of days. Each is looked at once.", "O(1)", "Only a few numbers are remembered."),
        draw.remember(
            "**Best run of neighbours → the best one that ends here,** for each place.",
            "**Drop the past as soon as it adds nothing.**",
            "**Think of a list with only losses.** It is the classic mistake here.",
        ),
    ]
