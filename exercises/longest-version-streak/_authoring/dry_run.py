def dry_run(versions):
    answer, steps = trace(lambda: longest_version_streak(versions), "if not best or (last - first, last) > (best[1] - best[0], best[1]):", "return best")
    ordered = sorted(set(versions))
    skipped = [v for v in ordered if v - 1 in ordered]
    figures = []
    best = []
    for now in sorted(steps[:-1], key=lambda note: note.first):
        streak = range(now.first, now.last + 1)
        new = not best or (now.last - now.first, now.last) > (best[1] - best[0], best[1])
        best = [now.first, now.last] if new else best
        figures.append(
            draw.row(
                f"{now.first - 1} is missing, so a streak starts at {now.first}. Count up while the next one is there",
                draw.cells(ordered, "grey", **{"green" if new else "blue": [i for i, v in enumerate(ordered) if v in streak]}),
                result=f"{now.first} to {now.last}: {len(streak)} long" + (", the best so far" if new else ""),
            )
        )
    return answer, [
        draw.idea(
            "We need the longest run of numbers that follow each other, such as 3, 4, 5. They can be anywhere in the list. Sorting would work, but there is a faster way.",
            "Put the numbers into a **set**, which can tell at once whether a number is there. Then count upwards, but **only from the start of a streak**: a number whose predecessor is missing. Starting in the middle would count the same numbers again and again.",
        ),
        draw.section(
            "1. Put the versions into a set",
            draw.text("Repeats disappear. A set has no order; the pictures here are sorted only to make them easier to read."),
            draw.row("As given", draw.cells(versions, "grey")),
            draw.row("The set", draw.cells(ordered, "blue")),
            code="stored = set(versions)",
        ),
        draw.section(
            "2. Count from every start",
            draw.text(f"Skipped, because the number before is there too: {', '.join(map(str, skipped)) or 'none'}."),
            *figures,
            draw.legend(green="Best streak so far", blue="Another streak", grey="Not in this streak"),
            draw.text("`(length, last)` compares two things at once: first the length, and only if that is equal, the last number. So the newer streak wins a tie."),
            code=draw.block("for first in stored:"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of versions. There is a loop in the loop, but the inner one runs only from the start of a streak. So each number is counted once, and checked as a start once.", "O(n)", "The set is a copy of the numbers."),
        draw.remember(
            "**Is x in there?** Use a set, not a list.",
            "**Count only from the start of a streak:** `x - 1` is missing.",
            "**Comparing tuples** decides by the first value, then by the second.",
        ),
    ]
