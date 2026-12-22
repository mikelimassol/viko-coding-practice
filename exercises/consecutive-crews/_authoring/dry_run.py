def dry_run(levels, size):
    answer, notes = trace(lambda: consecutive_crews(levels, size), "if crews == 0:", see=lambda now: (now.level, now.crews, dict(now.counts)))
    order = sorted(set(levels))
    figures = []
    for level, crews, counts in notes:
        crew = range(level, level + size)
        if not crews:
            figures.append(draw.text(f"Level {level}: nobody is left, so go on."))
            continue
        missing = next((member for member in crew if counts.get(member, 0) < crews), None)
        shown = sorted(set(order) | {member for member in crew if missing is None or member <= missing})
        text = f"Level {level}: {crews} left, so {crews} crew{'s start' if crews > 1 else ' starts'} here and need{'s' if crews == 1 else ''} {', '.join(map(str, crew))}"
        figures.append(
            draw.row(
                text + (f". There {'is' if crews == 1 else 'are'} not enough of level {missing}" if missing is not None else ""),
                draw.cells([counts.get(member, 0) for member in shown], "grey", {i: f"level {member}" for i, member in enumerate(shown)}, green=[i for i, member in enumerate(shown) if member in crew], red=[i for i, member in enumerate(shown) if member == missing]),
            )
        )
    return answer, [
        draw.idea(
            f"Everybody has to be in a crew of {size} with levels in a row. Which crews? Look at the person with the **lowest level**. Nobody below them is left, so they must be the first of their crew. There is no choice.",
            "Take that crew away, and the same is true for the lowest level that is left. When there is no choice at each step, no trying out is needed. That is a **greedy** solution.",
        ),
        draw.section(
            "1. Count the levels",
            draw.row("counts", draw.cells([levels.count(level) for level in order], "blue", {i: f"level {level}" for i, level in enumerate(order)})),
            *([] if len(levels) % size == 0 else [draw.text(f"{len(levels)} people can't be divided into crews of {size} anyway. The code doesn't check that, it finds out on the way.")]),
            code="counts = Counter(levels)",
        ),
        draw.section(
            "2. Build crews from the lowest level up",
            *figures,
            draw.text("The boxes show how many people are left before this step. Green ones each give one person for every crew."),
            draw.legend(green="Goes into the crew", grey="Stays", **({"red": "Not enough"} if answer is None else {})),
            code=draw.block("for level in sorted(counts):"),
        ),
        draw.section("3. The answer", draw.text("The lowest level of each crew." if answer is not None else "One crew can't be filled, and there was no other choice. So it is impossible."), draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of people. Sorting the levels takes the most time. After that, each person is taken away once.", "O(n)", "The counts of the different levels."),
        draw.remember(
            "**Look for the one that has no choice,** here the lowest. Start there.",
            "**`Counter` gives 0 for a level that is not there,** so no extra check is needed.",
            "**Take away several crews at once:** if two people have the lowest level, two crews start there.",
        ),
    ]
