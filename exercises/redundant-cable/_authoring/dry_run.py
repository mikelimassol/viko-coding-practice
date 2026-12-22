def dry_run(computers, cables):
    figures, state = [], []
    answer, notes = trace(
        lambda: redundant_cable(computers, cables),
        "small, large = top(a), top(b)",
        "return redundant",
        see=lambda now: (list(now.above), getattr(now, "a", None), getattr(now, "b", None)),
    )

    def top(above, computer):
        while above[computer] != computer:
            computer = above[computer]
        return computer

    colours = ["blue", "green", "amber", "red", "plain"]
    for number, (above, a, b) in enumerate(notes[:-1]):
        after = notes[number + 1][0]
        one, two = top(above, a), top(above, b)
        same = one == two
        tops = [top(after, computer) for computer in range(computers)]
        lines = [draw_edge(*cables[at]) for at in range(number) if at not in answer and cables[at][0] != cables[at][1]]
        if a != b:
            lines.append(draw_edge(a, b, label="new" if not same else "not needed", tone="red" if same else "green"))
        why = f"{a} and {b} are in the same group already, so cable {number} is not needed" if same else f"{a} and {b} are in different groups, so join them"
        if a == b:
            why = f"it leads from {a} back to {a}, so it is not needed"
        figures.append(
            draw_graph(
                f"Cable {number}, {a}–{b}: {why}",
                {computer: draw.cell(computer, colours[tops[computer] % 5] if tops.count(tops[computer]) > 1 else "grey", note="top" if tops[computer] == computer else "") for computer in range(computers)},
                lines,
            )
        )
        figures.append(draw.row("above", draw.cells(after, "plain", {i: str(i) for i in range(computers)})))
    return answer, [
        draw.idea(
            "A cable is not needed if its two computers are **connected already**. So we have to know, for any two computers, whether they are in the same group. Searching the network for every cable would be slow.",
            "Instead, each group has one computer as its **top**. Everybody points to somebody above, and following these pointers leads to the top. Two computers are in the same group if they have the same top. To join two groups, let one top point to the other. This is called **union-find**.",
        ),
        draw.section(
            "1. Add the cables one by one",
            draw.text("At the start, everybody is alone, and is their own top."),
            *figures,
            draw.text("Computers of the same colour are in one group, and grey ones are alone. `above` shows whom each computer points to, with its number below."),
            code=draw.block("for position, (a, b) in enumerate(cables):"),
        ),
        draw.section(
            "2. Find the top quickly",
            draw.text("Two tricks keep the ways short. The smaller group always goes below the larger one. And on the way up, each computer is pointed one step further, so the next search is shorter."),
            code=draw.block("def top(computer):"),
        ),
        draw.section("3. The answer", draw.text("The positions of the cables that are not needed."), draw.code(f"return {answer}")),
        draw.cost("O(n + c)", "`n` is the number of computers and `c` the number of cables. With the two tricks, finding the top takes only a few steps, however large the network is. Strictly speaking it is a tiny bit more, but it never matters.", "O(n)", "Two lists with one entry for each computer."),
        draw.remember(
            "**Are these two connected? → union-find,** if connections are only added.",
            "**Same top, same group.**",
            "**A connection inside a group makes a circle.** That is how to find circles in a network.",
        ),
    ]
