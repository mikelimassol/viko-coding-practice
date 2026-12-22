def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer):
        pile = step.names["pile"]._pile
        cells = [draw.cell(name, "blue", note=f"cheapest: {best[1]} {best[0]}") for name, best in pile]
        if cells:
            cells[-1]["tone"] = "green"
        if ".add(" in step.line:
            name, (price, best) = pile[-1]
            why = f"it is the cheapest so far ({price})" if name == best else f"the cheapest from below stays: {best} ({price})"
        elif ".take(" in step.line:
            why = f"take the top one, {step.value}. The painting below already knows its own cheapest"
        elif ".cheapest(" in step.line:
            why = f"read the note on the top painting: {step.value}"
        else:
            why = "an empty pile"
        figures.append(draw.row(f"{step.line.removeprefix('pile = ').removeprefix('pile.')}: {why}", cells))
    return answer, [
        draw.idea(
            "Putting on top and taking from the top is a normal stack. The hard part is `cheapest()`, which must not search the whole pile.",
            "The trick: with each painting, store a **note with the cheapest painting from the bottom up to here**. When something is taken off, the note on the next painting is still right, because nothing below it has changed.",
        ),
        draw.section(
            "1. Every painting carries a note",
            *figures,
            draw.legend(green="Top of the pile", blue="Below it"),
            code=draw.block("def add(self, name, price):"),
        ),
        draw.section(
            "2. Read the note",
            draw.text("With equal prices, the painting nearer to the top wins. That is why the code asks for *lower than*, not *lower or equal*, before it copies the old note."),
            draw.table(["Call", "Answer"], [[line["run"], value] for line, value in zip([s for s in script if s["check"]], answer)]),
            code=draw.block("def cheapest(self):"),
        ),
        draw.cost("O(1)", "Every method looks only at the top of the pile, however high it is. `min` over the whole pile would be `O(n)` for each question.", "O(n)", "`n` is the number of paintings. Each has one note."),
        draw.remember(
            "**Store the answer with each item,** and taking an item off brings back the older answer.",
            "**One variable for the cheapest is not enough:** after it is taken, you wouldn't know the next one.",
            "**Think about ties.** Here the later one wins.",
        ),
    ]
