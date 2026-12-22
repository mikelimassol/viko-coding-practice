def dry_run(jobs, n):
    names = []
    node = jobs
    while node:
        names.append(node.val)
        node = node.next
    count = len(names)
    answer = drop_nth_from_end(jobs, n)
    cells = ["front", *names]

    def picture(label, before, ahead, result=""):
        notes = {before: "before"}
        notes[ahead] = f"{notes[ahead]}, ahead" if ahead in notes else "ahead"
        return draw.row(label, draw.cells(cells, "grey", notes, blue=[before], green=[ahead]), joiner="→", result=result)

    first = [draw.row(f"Step {i}: ahead moves on", draw.cells(cells, "grey", {i: "ahead"}, green=[i]), joiner="→") for i in range(1, min(n, count) + 1)]
    if n > count:
        parts = [
            draw.section(
                f"1. Send one pointer {n} steps ahead",
                *first,
                draw.text(f"The next step falls off the end: there are only {count} jobs, so there is no {n}rd from the end. Return the list as it was." if n == 3 else f"The next step falls off the end: there are only {count} jobs. Return the list as it was."),
                draw.code("return " + " → ".join(map(str, names))),
                code=draw.block("for _ in range(n):"),
            )
        ]
    else:
        walk = [picture(f"The gap stays {n} steps", i, i + n) for i in range(count - n + 1)]
        gone = count - n + 1
        parts = [
            draw.section(f"1. Send one pointer {n} steps ahead", *first, code=draw.block("for _ in range(n):")),
            draw.section(
                "2. Move both until the front one is at the end",
                *walk,
                draw.legend(green="ahead", blue="before"),
                draw.text("Now `before` stands just in front of the job that has to go."),
                code=draw.block("while ahead.next is not None:"),
            ),
            draw.section(
                "3. Jump over it",
                draw.row("before now points to the job after it", draw.cells(cells, "plain", strike=[gone], red=[gone], blue=[gone - 1]), joiner="→"),
                draw.code("return " + (" → ".join(str(v) for i, v in enumerate(names, start=1) if i != gone) or "None")),
                code="before.next = before.next.next\nreturn front.next",
            ),
        ]
    return answer, [
        draw.idea(
            "In a **linked list**, each node only knows the next one. We can't walk backwards, and we don't know the length. So how do we find the n-th from the end in one pass?",
            f"Use **two pointers with a fixed gap**. The first one goes {n} steps ahead. Then both move together. When the first one is at the end, the second one is {n} steps behind it, just where we need it.",
        ),
        *parts,
        draw.cost("O(n)", "Here `n` is the length of the list. The front pointer walks through it once.", "O(1)", "There are two pointers, however long the list is."),
        draw.remember(
            "**The n-th from the end → two pointers, n steps apart.**",
            "**To remove a node, stop at the one before it.**",
            "**An extra node in front** makes removing the first job the same as any other.",
        ),
    ]
