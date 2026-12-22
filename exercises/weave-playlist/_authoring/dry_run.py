def dry_run(songs):
    def values(node):
        found = []
        while node:
            found.append(node.val)
            node = node.next
        return found

    start = values(songs)
    count = len(start)
    back = count // 3
    answer, steps = trace(
        lambda: weave_playlist(songs),
        "classic = classics",
        "return songs",
        see=lambda now: SimpleNamespace(line=now.line, all=values(now.songs), classics=values(getattr(now, "classics", None))),
    )
    figures, fixed = [], 0
    for now, after in zip(steps, steps[1:]):
        fixed += 3
        figures.append(draw.row(f"Put {now.classics[0]} behind the next two songs", draw.cells(after.all, "grey", blue=range(fixed), green=[fixed - 1]), joiner="→", result="classics left: " + (", ".join(map(str, after.classics)) or "none")))
    return answer, [
        draw.idea(
            "After every two songs from the front comes one from the back, starting with the last. But in a **linked list**, each song only knows the next one, so we can't walk backwards from the end.",
            "The way out: **cut** the list in two, **turn the second part around**, and then **weave** the two together. Each of these three steps is easy on its own.",
        ),
        draw.section(
            "1. Cut the list in two",
            draw.row(f"{count} songs, one in three comes from the back: {count} // 3 = {back}", draw.cells(start, "blue", green=range(count - back, count)), joiner="→"),
            draw.legend(blue="First part", green="Second part, the classics"),
            code=draw.block("end = songs", "end.next = None"),
        ),
        draw.section(
            "2. Turn the second part around",
            draw.row("classics", draw.cells(steps[0].classics, "green"), joiner="→"),
            draw.text("Each node gets a link to the one **before** it. Python works out the whole right side first and then sets all three names, so nothing is lost on the way."),
            code="classics = None\nwhile node is not None:\n    node.next, classics, node = classics, node, node.next",
        ),
        draw.section(
            "3. Weave them together",
            *figures,
            draw.legend(green="Just put in", blue="In the right order", grey="Still to come"),
            draw.code("return " + " → ".join(map(str, values(answer)))),
            code=draw.block("while classics is not None:"),
        ),
        draw.cost("O(n)", "`n` is the number of songs. Each step walks through the list, or a part of it, once.", "O(1)", "Only links are changed. Copying the songs to a Python list would be easier, but takes `O(n)` memory."),
        draw.remember(
            "**Need the end of a linked list first? Turn that part around.**",
            "**Three small steps** (cut, turn, weave) are easier to get right than one clever loop.",
            "**`end.next = None`** really cuts the list. Without it, the two parts would still hang together.",
        ),
    ]
