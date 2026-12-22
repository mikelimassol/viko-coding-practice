def dry_run(pattern, names):
    parts = trace(lambda: mini_pattern_matcher(pattern, names), "return [name for name in names if matches(parts, name)]", see=lambda now: list(now.parts) if now.function == "mini_pattern_matcher" else None)[1][0]
    shown = [letter + sign for letter, sign in parts]
    grids = []
    for name in names:
        fits, lines = trace(lambda: matches(parts, name), "reached = following", see=lambda now: list(now.following))
        header = [draw.cell("part"), draw.cell("–"), *draw.cells(name, "plain")]
        rows = [[draw.cell("–"), *[draw.cell("yes" if i == 0 else "·", "green" if i == 0 else "grey") for i in range(len(name) + 1)]]]
        for part, line in zip(shown, lines, strict=True):
            rows.append([draw.cell(part), *[draw.cell("yes" if value else "·", "green" if value else "grey") for value in line]])
        grids.append(draw.grid(f"{name}: " + ("the last box says yes, so it fits" if fits else "the last box is empty, so it doesn't fit"), [header, *rows]))
    meaning = {"": "exactly once", "?": "once or not at all", "+": "once or more"}
    answer = mini_pattern_matcher(pattern, names)
    return answer, [
        draw.idea(
            "A `?` or a `+` leaves several possibilities open: does this letter belong to this part, or to the next one? Trying everything can take extremely long.",
            "So don't follow one possibility after another. Note for each part **all the places in the name** it can have got to. The next part only needs these places. This is **dynamic programming**: a table with the parts on one side and the letters on the other.",
        ),
        draw.section(
            "1. Cut the pattern into parts",
            draw.table(["Part", "Meaning"], [[part, ("any letter" if letter == "_" else letter) + ", " + meaning[sign]] for part, (letter, sign) in zip(shown, parts, strict=True)]),
            code=draw.block("for character in pattern:"),
        ),
        draw.section(
            "2. Fill in one table for each name",
            *grids,
            draw.text("Read a box like this: the parts down to this line can match the name up to this letter. The first column, –, stands for no letters at all."),
            draw.text("A box says yes if the letter fits **and** the box up and to the left says yes. With a `?`, the box above is enough, because the part may be missing. With a `+`, the box on the left is enough too, because the part may match again."),
            code=draw.block("for letter, sign in parts:"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}"), code="return [name for name in names if matches(parts, name)]"),
        draw.cost("O(p × n)", "For each name. `p` is the number of parts and `n` the length of the name. Each box of the table needs only a few steps.", "O(n)", "Only one line of the table is kept."),
        draw.remember(
            "**Pattern and text → a table** of parts and letters.",
            "**The whole name has to fit.** Only the last box counts.",
            "**Three ways to a yes:** from the corner, from above (missing), from the left (again).",
        ),
    ]
