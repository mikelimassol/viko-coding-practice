def dry_run(amounts):
    answer, steps = trace(
        lambda: zero_sum_adjustments(amounts),
        "if first > 0:",
        "if total > 0:",
        "return groups",
    )
    ordered = steps[0].amounts
    figures = []
    for now in steps[:-1]:
        if now.line.startswith("if first"):
            if now.first > 0:
                figures.append(draw.text(f"**first = {now.first}** is above zero. Everything after it is too, so no sum can be 0 any more. Stop."))
            elif now.index and now.first == ordered[now.index - 1]:
                figures.append(draw.text(f"**first = {now.first}** again, at position {now.index}. It would only give the same groups, so skip it."))
            else:
                figures.append(draw.text(f"**first = {now.first}**, at position {now.index}. The other two must add up to {-now.first}."))
            continue
        low, high, total = now.low, now.high, now.total
        why = "too much, so take a smaller high" if total > 0 else "too little, so take a larger low" if total < 0 else "a group! Save it and move low on"
        figures.append(
            draw.row(
                f"{now.first} + {ordered[low]} + {ordered[high]}: {why}",
                draw.cells(ordered, "grey", {now.index: "first", low: "low", high: "high"}, plain=range(low, high), blue=[now.index], **{"green" if total == 0 else "amber": [low, high]}),
                result=f"= {total}",
            )
        )
    return answer, [
        draw.idea(
            "We need all groups of three amounts that add up to 0. Sort the amounts first. Then fix the first one, and the question gets smaller: **which two of the rest add up to the opposite?**",
            "In a sorted list, two pointers answer that quickly: if the sum is too large, make the higher one smaller; if it is too small, make the lower one larger.",
            "Sorting also puts equal amounts next to each other, so it is easy to skip them and not report the same group twice.",
        ),
        draw.section(
            "1. Sort the amounts",
            draw.row("As given", draw.cells(amounts, "grey")),
            draw.row("Sorted", draw.cells(ordered, "blue")),
            code="amounts = sorted(amounts)",
        ),
        draw.section(
            "2. Fix one, and find the other two",
            *figures,
            draw.legend(blue="The first one", green="Sum is 0", amber="Sum is not 0", grey="Ruled out"),
            code=draw.block("for index, first in enumerate(amounts):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost(
            'O(n²)',
            '`n` is the number of amounts. For each first amount, the two pointers walk over the rest once: n times n steps. Sorting takes less than that. Trying all groups of three would be `O(n³)`.',
            'O(n)',
            '`sorted` makes a copy of the list.',
        ),
        draw.remember(
            "**Three numbers = one loop + two pointers.**",
            "**Sort first:** the pointers need it, and so does skipping equal amounts.",
            "**Skip repeats in both places:** for the first number, and for `low` after a hit.",
        ),
    ]
