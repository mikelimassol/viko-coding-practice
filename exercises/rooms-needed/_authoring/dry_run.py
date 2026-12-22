def dry_run(meetings):
    answer, steps = trace(lambda: rooms_needed(meetings), "in_use += change", "return [most, first_time]")
    changes = steps[-1].changes
    names = [f"{time}: {'+1' if change > 0 else '-1'}" for time, change in changes]
    figures = []
    for at, now in enumerate(steps[:-1]):
        after = now.in_use + now.change
        new = after > now.most
        what = "a meeting starts" if now.change > 0 else "a meeting ends"
        figures.append(
            draw.row(
                f"Minute {now.time}: {what}" + (f". More rooms than ever before, so note minute {now.time}" if new else ""),
                draw.cells(names, "grey", blue=range(at), **{"green" if new else "amber": [at]}),
                result=f"in_use = {now.in_use} {'+' if now.change > 0 else '-'} 1 = {after}, most = {max(after, now.most)}",
            )
        )
    return answer, [
        draw.idea(
            "How many meetings run at the same time? The number changes only when one **starts** or **ends**. So forget the meetings, and look only at these moments.",
            "Write +1 for each start and -1 for each end, sort them by time, and add them up on the way. This is called a **sweep line**: like moving a ruler over a calendar from left to right.",
        ),
        draw.section(
            "1. Turn the meetings into moments",
            draw.row("The meetings", draw.cells([f"{a}–{b}" for a, b in meetings], "blue")),
            draw.row("The moments, sorted", draw.cells(names, "grey")),
            draw.text("If one meeting ends at the minute another starts, -1 comes before +1, because -1 is smaller. So the room is free again before it is needed."),
            code=draw.block("for start, end in meetings:") + "\n...\nchanges.sort()",
        ),
        draw.section(
            "2. Count along",
            *figures,
            draw.legend(amber="This moment", green="A new highest number", blue="Done", grey="Still to come"),
            code=draw.block("for time, change in changes:"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of meetings. There are 2n moments, and sorting them is the slowest step.", "O(n)", "The list of moments is twice as long as the list of meetings."),
        draw.remember(
            "**How many at the same time? +1 at each start, -1 at each end.**",
            "**Think about ties:** does an end come before a start at the same minute?",
            "**`>` and not `>=`** keeps the *first* time with the highest number.",
        ),
    ]
