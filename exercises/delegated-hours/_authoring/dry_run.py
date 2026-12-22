def dry_run(plan):
    answer, steps = trace(
        lambda: delegated_hours(plan),
        "return",
        see=lambda now: (now.group, now.times, now.total) if now.function == "hours" else None,
    )
    picture = draw_branches(
        "The plan as a tree. Under each number is how often it counts",
        (plan, 1, True),
        lambda item: [(below, item[1] + (len(below) > 1) if isinstance(below, list) else item[1], False) for below in item[0]] if isinstance(item[0], list) else [],
        lambda item: draw.cell("plan" if item[2] else "group", "blue", note=f"× {item[1]}") if isinstance(item[0], list) else draw.cell(item[0], "green", note=f"× {item[1]}"),
    )

    def total(group, times):
        parts = []
        for item in group:
            parts.append(f"hours({item})" if isinstance(item, list) else f"{item} × {times}")
        return " + ".join(parts)

    rows = [[str(group), times, total(group, times), result] for group, times, result in filter(None, steps)]
    return answer, [
        draw.idea(
            "A group can hold tasks and other groups, to any depth. That calls for **recursion**, a function that calls itself: a group inside a group is the same problem, only smaller.",
            "On the way down, each call must know how often its hours count. So `times` goes along. It grows by one for each group of **two or more**. A group with only one thing in it changes nothing.",
        ),
        draw.section("1. How often does each task count?", picture, draw.legend(blue="A group", green="A task with its hours"), code="total += hours(item, times + (len(item) > 1))"),
        draw.section(
            "2. Add up each group",
            draw.table(["Group", "times", "Sum", "Result"], rows),
            draw.text("The inner groups are finished first. `len(item) > 1` is `True` or `False`, and Python counts these as 1 and 0."),
            code=draw.block("def delegated_hours(plan):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of tasks and groups. Each is looked at once.", "O(depth)", "Python remembers one open call for each group we are inside of."),
        draw.remember(
            "**Nested lists → recursion.** One case for a number, one for a list.",
            "**What depends on the depth goes down as an argument.** What is added up comes back as the result.",
            "**Look for the exception in the rules:** here, groups of one don't count.",
        ),
    ]
