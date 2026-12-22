def dry_run(formula):
    answer, steps = trace(lambda: tidy_formula(formula), "if character == '\"':", "for place in still_open:")
    loops = [now for now in steps if now.line.startswith("if")]
    end = next(now for now in steps if now.line.startswith("for"))
    letters = [c.replace(" ", "␣") for c in formula]
    figures = []
    for now in loops:
        c, place = now.character, now.place
        if c not in '()"':
            continue
        if c == '"':
            why, tone = ("the text ends here" if now.in_text else "a text starts here: brackets inside it don't count"), "amber"
        elif now.in_text:
            why, tone = "is inside a text, so leave it alone", "grey"
        elif c == "(":
            why, tone = "opens, so remember its place", "blue"
        elif now.still_open:
            why, tone = f"closes the bracket at place {now.still_open[-1]}", "green"
        else:
            why, tone = "has nothing to close, so take it out", "red"
        partner = [now.still_open[-1]] if tone == "green" else []
        figures.append(draw.row(f"Place {place}: {c} {why}", draw.cells(letters, "grey", **{tone: [place, *partner]})))
    removed = [i for i, c in enumerate(end.kept) if c == ""] + list(end.still_open)
    return answer, [
        draw.idea(
            "Some brackets in the formula have no partner, and we want to take out exactly those. A **stack** finds the partners: the bracket opened last has to be closed first.",
            "Two kinds are left over. A closing bracket with **nothing open** is known to be wrong at once. An opening bracket that is **never closed** shows only at the end.",
        ),
        draw.section(
            "1. Find the partners",
            *figures,
            draw.legend(blue="Opens", green="A pair", red="No partner", amber="Quotes", grey="Everything else"),
            code=draw.block("for place, character in enumerate(formula):"),
        ),
        draw.section(
            "2. Take out what is left over",
            draw.text(f"Still open at the end: {', '.join(f'place {p}' for p in end.still_open) or 'nothing'}. An empty text in the list makes the character disappear, and all the other places stay the same."),
            draw.row("The formula", draw.cells(letters, "green", strike=removed, red=removed)),
            draw.code(f"return {answer!r}"),
            code=draw.block("for place in still_open:"),
        ),
        draw.cost("O(n)", "`n` is the length of the formula. It is read once, and joining the characters at the end takes another pass.", "O(n)", "`kept` is a copy of the formula, and the stack can hold many places."),
        draw.remember(
            "**Put the places on the stack,** not the brackets, because you need to know which one to take out.",
            "**Mark first, remove later.** Deleting while you go would move all the other places.",
            "**`in_text`** is a switch that each quote turns around.",
        ),
    ]
