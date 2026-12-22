def dry_run(length, boats):
    answer, steps = trace(lambda: convoy_count(length, boats), "if remaining * pace > distance * speed:", "return convoys")
    ordered = sorted(boats, reverse=True)
    names = [f"at {position}, speed {speed}" for position, speed in ordered]
    figures, convoys = [], []
    for at, now in enumerate(steps[:-1]):
        hours = f"{now.remaining} ÷ {now.speed} = {now.remaining / now.speed:g} hours"
        alone = now.remaining * now.pace > now.distance * now.speed
        if not convoys:
            why = f"{hours}. It is the first boat, so it starts a convoy"
        elif alone:
            why = f"{hours}, later than the convoy ahead ({now.distance / now.pace:g}). It never catches up: a new convoy"
        else:
            why = f"{hours}, not later than the boat ahead ({now.distance / now.pace:g}). It catches up and joins"
        if alone:
            convoys.append([at])
        else:
            convoys[-1].append(at)
        figures.append(draw.row(why, draw.cells(names, "grey", blue=convoys[-1], green=[at])))
        figures.append(draw.code(f"convoys = {[len(c) for c in convoys]}"))
    return answer, [
        draw.idea(
            "A fast boat behind a slow one can't overtake. It has to slow down, and from then on they travel together: a convoy.",
            "So ask for each boat: **when would it reach the lock if nothing were in its way?** Go from the boat nearest to the lock to the one furthest away. If a boat would arrive no later than the convoy ahead, it catches up. If it would arrive later, it never does, and leads a convoy of its own.",
        ),
        draw.section(
            "1. Start with the boat nearest to the lock",
            draw.row("Sorted by position, largest first", draw.cells(names, "blue")),
            *figures,
            draw.legend(green="This boat", blue="The rest of its convoy", grey="Other boats"),
            draw.text("The code doesn't divide, because division rounds, and two equal times could look different. `a / b > c / d` is the same question as `a * d > c * b` when b and d are above zero."),
            code=draw.block("for position, speed in sorted(boats, reverse=True):"),
        ),
        draw.section("2. The answer", draw.text("The first number belongs to the convoy that arrives first."), draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of boats. Sorting is the slowest step. After that, each boat is compared once, with the convoy just ahead.", "O(n)", "The sorted copy of the boats."),
        draw.remember(
            "**Turn speed into arrival time.** Then the boats are easy to compare.",
            "**Go from the front to the back,** because a boat is only held up by those ahead.",
            "**Compare fractions by multiplying,** and nothing is rounded.",
        ),
    ]
