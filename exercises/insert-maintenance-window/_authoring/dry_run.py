def dry_run(windows, new_window, gap):
    answer, steps = trace(lambda: insert_maintenance_window(windows, new_window, gap), "if start - window[1] >= gap:", "return [*before, [start, end], *after]")
    names = [f"{a}–{b}" for a, b in windows]
    figures = []
    for at, now in enumerate(steps[:-1]):
        a, b = now.window
        if now.start - b >= gap:
            tone, why = "blue", f"ends {now.start - b} minutes before {now.start}: far enough, so it stays in front"
        elif a - now.end >= gap:
            tone, why = "amber", f"starts {a - now.end} minutes after {now.end}: far enough, so it stays behind"
        else:
            after = steps[at + 1]
            tone, why = "green", f"is too close to {now.start}–{now.end}: join them"
        figures.append(draw.row(f"{names[at]} {why}", draw.cells(names, "grey", **{tone: [at]}), result=f"the new window is now {min(now.start, a)}–{max(now.end, b)}" if tone == "green" else ""))
    end = steps[-1]
    middle = len(end.before)
    return answer, [
        draw.idea(
            "The windows are sorted and far enough apart. The new one can touch some of them. Each old window has one of three fates: it lies clearly **before** the new one, clearly **after** it, or it is **too close** and melts into it.",
            f"*Clearly* means at least {gap} minutes between them. When two windows melt together, the new window grows, and the next one is compared with the grown window.",
        ),
        draw.section(
            "1. Sort each window into before, after or join",
            draw.row("The new window", draw.cells([f"{new_window[0]}–{new_window[1]}"], "green")),
            *figures,
            draw.legend(blue="Before", green="Joined", amber="After", grey="Other windows"),
            code=draw.block("for window in windows:"),
        ),
        draw.section(
            "2. Put the three parts together",
            draw.row("The result", draw.cells([f"{a}–{b}" for a, b in answer], blue=range(middle), green=[middle], amber=range(middle + 1, len(answer)))),
            draw.code(f"return {answer}"),
            code="return [*before, [start, end], *after]",
        ),
        draw.cost("O(n)", "`n` is the number of windows. They are sorted already, so one pass is enough.", "O(n)", "The result is a new list."),
        draw.remember(
            "**Two intervals: before, after, or joined.** Check the two easy cases first, and the rest is joined.",
            "**To join, take the smaller start and the larger end.**",
            "**The star in `[*before, …]`** puts the items of a list into the new one.",
        ),
    ]
