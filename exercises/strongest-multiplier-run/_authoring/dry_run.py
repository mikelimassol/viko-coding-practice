def dry_run(multipliers):
    answer, notes = trace(
        lambda: strongest_multiplier_run(multipliers),
        "if best is None or (-high[0], high[1]) < (-best[0], best[1]):",
        see=lambda now: (now.multiplier, now.options, now.high, now.low, now.best),
    )
    rows, end = [], 0
    for number, (multiplier, options, high, low, best) in enumerate(notes):
        better = best is None or (-high[0], high[1]) < (-best[0], best[1])
        if better:
            best, end = high, number
        rows.append([multiplier, ", ".join(str(option[0]) for option in options), f"{high[0]} ({high[1]})", f"{low[0]} ({low[1]})", f"{best[0]} ({best[1]})" + (" new" if better else "")])
    return answer, [
        draw.idea(
            "We look for neighbours whose product is as high as possible. For a sum, it would be enough to keep the best run that ends here. For a product, there is a catch: a **negative number turns everything around**. The lowest product can become the highest.",
            "So keep two values for the runs that end here: the **highest and the lowest**. For the next number, there are three options: start again with it, or multiply it with the highest, or with the lowest.",
        ),
        draw.section(
            "1. Number by number",
            draw.row("multipliers", draw.cells(multipliers, "blue", red=[i for i, value in enumerate(multipliers) if value < 0])),
            draw.table(["Number", "Alone, × highest, × lowest", "Highest", "Lowest", "Best so far"], rows),
            draw.text("The length of the run is in brackets. At the same score, the shorter run wins. Before the first number, highest and lowest are 1 with the length 0, so all three options are the same."),
            code=draw.block("for multiplier in multipliers:"),
        ),
        draw.section(
            "2. The answer",
            draw.row("The best run", draw.cells(multipliers, "grey", green=range(end - answer[1] + 1, end + 1)), result=f"= {answer[0]}"),
            draw.code(f"return {answer}"),
            code="return list(best)",
        ),
        draw.cost("O(n)", "`n` is the number of multipliers. For each, there are three options to compare.", "O(1)", "Only the highest, the lowest and the best run are kept."),
        draw.remember(
            "**Best product of neighbours → keep the highest and the lowest.**",
            "**A 0 ends every run.** The next number starts again by itself.",
            "**Work out both new values from the old ones,** before you overwrite one of them.",
        ),
    ]
