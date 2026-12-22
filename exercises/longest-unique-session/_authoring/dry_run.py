def dry_run(pages):
    answer, steps = trace(
        lambda: longest_unique_session(pages),
        "if last_seen.get(page, -1) >= start:",
        "if index - start + 1 > best_length:",
        "return pages[best_start : best_start + best_length]",
    )
    figures = []
    for before, now in zip(steps[:-1:2], steps[1:-1:2]):
        length = now.index - now.start + 1
        seen = before.last_seen.get(now.page)
        if seen is None:
            why = f"{now.page} is new, so the run grows"
        elif now.start > before.start:
            why = f"{now.page} is already in the run, at position {seen}. Start again just after it, at {now.start}"
        else:
            why = f"{now.page} was seen at position {seen}, but that is before the run, so it doesn't matter"
        news = length > now.best_length
        figures.append(
            draw.row(
                f"Position {now.index}: {why}",
                draw.cells(
                    pages,
                    "grey",
                    {now.start: "start"},
                    **{"green" if news else "blue": range(now.start, now.index + 1)},
                    red=[seen] if now.start > before.start else [],
                ),
                result=f"length {now.index} - {now.start} + 1 = {length}" + (", the longest so far" if news else f", the longest stays {now.best_length}"),
            )
        )
        figures.append(draw.code(f"last_seen = {now.last_seen}"))
    last = steps[-1]
    return answer, [
        draw.idea(
            "We want the longest run of pages with no page twice. Walk through the list and keep a **window**: the run that ends at the current page.",
            "When a page comes up that is already inside the window, everything up to its earlier visit has to go. A dictionary, `last_seen`, remembers where each page was last, so we can jump there at once instead of searching.",
        ),
        draw.section(
            "1. Slide the window over the pages",
            *figures,
            draw.legend(green="Longest run so far", blue="Current run", red="The earlier visit", grey="Outside the run"),
            code=draw.block("for index, page in enumerate(pages):"),
        ),
        draw.section(
            "2. Cut out the best run",
            draw.text(f"`pages[a:b]` takes the positions from `a` up to, but not including, `b`. Here that is `pages[{last.best_start}:{last.best_start + last.best_length}]`."),
            draw.row("The longest run", draw.cells(answer, "green")),
            code="return pages[best_start : best_start + best_length]",
        ),
        draw.cost(
            'O(n)',
            '`n` is the number of pages. One loop, and looking something up in a dictionary takes about the same time however large it is.',
            'O(n)',
            'If all the pages are different, `last_seen` remembers every one of them.',
        ),
        draw.remember(
            "**Remember the last position** of everything you have seen.",
            "**A repeat only matters inside the window.** That is why the code compares it with `start`.",
            "**`start` only moves forward**, never back.",
        ),
    ]
