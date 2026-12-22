def dry_run(on_call, required):
    answer, steps = trace(
        lambda: skills_covering_shift(on_call, required),
        "while still_needed == 0:",
        "leaving = on_call[first]",
        "return best",
    )
    figures, last = [], None
    for now in steps[:-1]:
        window = range(now.first, now.last + 1)
        notes = {now.first: "first", now.last: "last"} if now.first <= now.last else {}
        if now.line.startswith("while"):
            if now.last == last and now.still_needed:
                figures.append(draw.text(f"Without the first person, the group is no longer complete. Missing now: {now.still_needed}."))
            if now.last == last or now.still_needed == 0:
                continue
            last = now.last
            label = f"{now.skill} joins. Still {now.still_needed} to find"
            tone = "blue"
        else:
            if now.last != last:
                figures.append(draw.text(f"**{now.skill} joins, and the group is complete.** Now try to make it smaller from the front."))
                last = now.last
            label = f"Complete with {len(window)} in a row, from {now.first} to {now.last}. The best is {now.best}. Now let {on_call[now.first]} go"
            tone = "green"
        figures.append(draw.row(label, draw.cells(on_call, "grey", notes, **{tone: window})))
        figures.append(draw.code(f"missing = {now.missing}"))
    return answer, [
        draw.idea(
            "We need the **shortest stretch** of the list that has all the required skills. A sliding window finds it: let it grow at the end until it has everything, then drop people at the front for as long as it stays complete.",
            "`missing` is a dictionary with how many of each skill are still needed. It goes **below zero** when there are more people than needed. `still_needed` is the sum of what is missing, so one look at it tells whether the group is complete.",
        ),
        draw.section(
            "1. Grow until complete, then shrink",
            draw.code(f"missing = {dict(required)}, still_needed = {sum(required.values())}"),
            *figures,
            draw.legend(green="Complete", blue="Not complete yet", grey="Outside the window"),
            code=draw.block("for last, skill in enumerate(on_call):"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"The shortest complete stretch goes from position {answer[0]} to {answer[1]}." if answer else "The window was never complete, so `best` is still the empty list."),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(n)',
            '`n` is the number of people. `last` moves forward n times, and `first` moves forward at most n times in total, never back. Together that is at most 2 × n steps.',
            'O(skills)',
            '`missing` has one number for each required skill, however long the list of people is.',
        ),
        draw.remember(
            "**Grow to make it complete, shrink to make it short.**",
            "**Count what is missing** instead of checking all the skills again at every step.",
            "**A number below zero** is a spare person: letting one go does no harm.",
        ),
    ]
