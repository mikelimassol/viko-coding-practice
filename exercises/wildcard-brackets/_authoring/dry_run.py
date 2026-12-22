def dry_run(printout):
    answer, notes = trace(lambda: wildcard_brackets(printout), "if highest < 0:", see=lambda now: (now.character, now.lowest, now.highest, now.unclosed, now.unopened))
    rows = []
    for character, lowest, highest, unclosed, unopened in notes:
        does = {"(": "opens one", ")": "closes one"}.get(character, "can do either, or nothing")
        rows.append([character, does, f"{max(lowest, 0)} to {highest}" if highest >= 0 else "below 0", unclosed, unopened])
    failed = notes[-1][2] < 0
    lowest = max(notes[-1][1], 0)
    return answer, [
        draw.idea(
            "A `?` can be `(`, `)` or nothing. Trying all three each time would give 3 × 3 × 3 … ways. But we only need to know **how many brackets can be open** at each point, and that is always a whole range, from a lowest to a highest number.",
            "`(` moves both ends of the range up, `)` moves both down, and `?` makes the range wider on both sides. The number of open brackets can't be below 0. If even the highest gets below 0, there is a `)` too many. At the end, 0 has to be in the range.",
            "To count how many `?` are really needed, count the brackets that have no partner. Each of them needs a `?` of its own.",
        ),
        draw.section(
            "1. Sign by sign",
            draw.row("printout", draw.cells(printout, "plain", amber=[i for i, sign in enumerate(printout) if sign == "?"])),
            draw.table(["Sign", "What it does", "Can be open", "( without )", ") without ("], rows),
            draw.text("The last two columns leave the `?` out and count only the real brackets."),
            code=draw.block("for character in printout:"),
        ),
        draw.section(
            "2. The answer",
            draw.text(
                "Even with every `?` as `(`, there is a `)` that closes nothing. So it is impossible."
                if failed
                else f"At the end, at least {lowest} bracket{'s are' if lowest > 1 else ' is'} still open. So it is impossible."
                if lowest
                else f"0 is in the range, so it works. {notes[-1][3]} open and {notes[-1][4]} closing brackets have no partner, so {answer} `?` {'are' if answer != 1 else 'is'} needed."
            ),
            draw.code(f"return {answer}"),
            code="return unclosed + unopened if lowest == 0 else None",
        ),
        draw.cost("O(n)", "`n` is the number of signs. Each is looked at once.", "O(1)", "Only four numbers are remembered."),
        draw.remember(
            "**Many possibilities → keep only the range** from the lowest to the highest.",
            "**The lowest never goes below 0,** because a `?` can also be nothing.",
            "**Two checks:** the highest on the way, the lowest at the end.",
        ),
    ]
