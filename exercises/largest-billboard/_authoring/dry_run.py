def dry_run(heights):
    answer, steps = trace(lambda: largest_billboard(heights), "growing.append((first, height))", "return best")
    figures, before = [], []
    for now in steps[:-1]:
        position, height = now.position, now.height
        last = position == len(heights)
        after = [*now.growing, (now.first, height)]
        ended = [entry for entry in before if entry not in now.growing]
        figures.append(draw.text(f"**The end.** An extra building of height 0 ends every board that is still open." if last else f"**Position {position}: height {height}.**"))
        for first, board in reversed(ended):
            width = position - first
            area = width * board
            figures.append(
                draw.row(
                    f"A board of height {board} ends just before, because {height} is not higher",
                    draw.cells(heights, "grey", green=range(first, position)),
                    result=f"{width} wide × {board} high = {area}",
                )
            )
        if not last:
            figures.append(draw.row("growing: boards that can still get wider", [draw.cell(f"height {h}", "blue", note=f"from {f}") for f, h in after]))
            if ended:
                figures.append(draw.text(f"The new board of height {height} can start at position {now.first}, because the buildings from there on are at least as high."))
        figures.append(draw.code(f"best = {now.best}"))
        before = after
    return answer, [
        draw.idea(
            "A billboard hangs over neighbouring buildings and can only be as high as the lowest of them. We want the largest area.",
            "For each height, the board gets as wide as it can until a **lower building** stops it. So keep a list of boards that can still grow. Their heights always go up from left to right: a lower building has ended all the higher ones.",
            "Such a list is called a **monotonic stack**: we only add and remove at its end, and it always stays sorted.",
        ),
        draw.section(
            "1. Walk from left to right",
            *figures,
            draw.legend(green="The board that ends", blue="Boards that can still grow", grey="Other buildings"),
            draw.text("`rank` is `(area, width)`, so with equal areas the wider board wins."),
            code=draw.block("for position, height in enumerate([*heights, 0]):"),
        ),
        draw.section("2. The answer", draw.text("It is `[first building, last building, height]`." if answer else "No board has a height above 0, so there is no answer."), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of buildings. There is a `while` in the `for`, but each building is added once and removed at most once.", "O(n)", "If the buildings only get higher, all of them are in the list at the end."),
        draw.remember(
            "**\"Until the next lower one\" → monotonic stack.**",
            "**A 0 at the end** clears the list, so there is no special code after the loop.",
            "**A loop in a loop is not always slow.** Count how often each item is touched.",
        ),
    ]
