def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer):
        times = step.names["times"]
        lower = sorted(-m for m in times._lower)
        upper = sorted(times._upper)
        cells = [draw.cell(m, "green" if i == len(lower) - 1 else "blue", note="top" if i == len(lower) - 1 else "") for i, m in enumerate(lower)]
        cells += [draw.cell(m, "amber", note="top" if i == 0 else "") for i, m in enumerate(upper)]
        call = step.line.removeprefix("times.").removeprefix("times = ")
        if call.startswith("add"):
            grew = "lower" if len(lower) > len(upper) else "upper"
            figures.append(draw.row(f"{call}: the {grew} half grows by one", cells))
        elif call.startswith("median"):
            figures.append(draw.row(f"{call}: " + ("the highest of the lower half" if cells else "there are no times yet"), cells, result=str(step.value)))
    return answer, [
        draw.idea(
            "The median is the value in the middle. If we cut all the times into a **lower half** and an **upper half**, the lower median is simply the highest value of the lower half.",
            "Each half is a **heap**, which gives one end of a group at once: the highest of the lower half, and the lowest of the upper half. That is all we ever need, so nothing has to be fully sorted.",
            "Python's heap gives the smallest item. For the lower half we want the largest, so its numbers are stored with a minus.",
        ),
        draw.section(
            "1. Keep the two halves balanced",
            *figures,
            draw.legend(blue="Lower half", green="The median", amber="Upper half"),
            draw.text("The lower half has as many times as the upper one, or one more. A new time first goes through the **other** half: `heappushpop` puts it in and takes the one from the top out. That one moves over. So every time ends up on its right side."),
            code=draw.block("def add(self, minutes):"),
        ),
        draw.section("2. Read the median", draw.table(["Call", "Answer"], [[s["run"], value] for s, value in zip([s for s in script if s["check"]], answer)]), code=draw.block("def median(self):")),
        draw.cost("O(log n)", "`n` is the number of times so far. Adding one takes a few steps down the heaps, about `log n`. Reading the median takes one step, `O(1)`.", "O(n)", "Every time is stored in one of the halves."),
        draw.remember(
            "**The middle of a stream → two heaps,** one for each half.",
            "**Push through the other half,** and you don't have to compare anything yourself.",
            "**Minus signs** turn Python's heap around.",
        ),
    ]
