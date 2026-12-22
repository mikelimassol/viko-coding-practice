def dry_run(script):
    answer, figures = [], []

    def chain(lst):
        values, node = [], lst._head
        while node:
            values.append(node.value())
            node = node.next()
        return values

    at = 0
    for step in play(script, answer):
        sut = step.names["sut"]
        values = chain(sut)
        line = step.line
        notes = {0: "head"} if values else {}
        tones = {"green": [0]} if values else {}
        if "reversed" in line:
            figures.append(draw.row("sut: the newest value is at the head", draw.cells(values, "blue"), joiner="→"))
            figures.append(draw.row("sut.reversed(): push them one by one into a new list. The first one pushed ends up last", draw.cells(chain(sut.reversed()), "green"), joiner="→"))
            continue
        if line.startswith("current = current.next"):
            at += 1
        if "current" in line:
            if at < len(values):
                if line.startswith("current ="):
                    figures.append(draw.row(f"{line}: " + ("start at the head" if at == 0 else "one step on"), draw.cells(values, "blue", {at: "current"}, green=[at]), joiner="→"))
            elif line.startswith("current ="):
                figures.append(draw.text("One more `next()` gives `None`: that was the last node."))
            continue
        if line.startswith("sut = "):
            why = "push the values one by one. Each new one goes to the front, so the last one is the head" if len(values) > 1 else "one value, one node" if values else "an empty list"
        elif ".push(" in line:
            why = "a new node in front of the others"
        elif ".pop(" in line:
            why = "take the head off, and the next node becomes the head"
        elif line.startswith("len("):
            why = "read the counter"
        elif line.startswith("list("):
            why = "follow the links from the head, and collect the values"
        else:
            why = "the value of the first node"
        figures.append(draw.row(f"{line}: {why}", draw.cells(values, "blue", notes, **tones), joiner="→", result=f"{step.value}" if step.value is not None and not line.startswith("sut = ") else ""))
    used = " ".join(line["run"] for line in script)
    parts = [draw.section("1. Follow the calls", *figures, draw.legend(green="The node we look at", blue="Other nodes"), code=draw.block("def push(self, value):"))]
    if ".pop(" in used:
        parts.append(draw.section("2. Take the first one off", draw.text("Remember the value first. After `_head` has moved on, nothing points to the old node any more, and Python clears it away."), code=draw.block("def pop(self):")))
    elif "list(" in used:
        parts.append(
            draw.section(
                "2. How a loop walks through it",
                draw.text("`list` and `for` ask for an **iterator**, an object that hands out one value at a time. It remembers where it is in `current`. At the end, it raises `StopIteration`, and the loop stops."),
                code=draw.block("def __next__(self):"),
            )
        )
    checks = [[line["run"], value] for line, value in zip([s for s in script if s["check"]], answer)]
    parts.append(draw.section(f"{len(parts) + 1}. The answers", draw.table(["Call", "Answer"], checks)))
    return answer, [
        draw.idea(
            "A **linked list** is a chain. Each node holds a value and knows the next node. The list itself only remembers the first one, the `head`.",
            "Adding at the head is quick: the new node points to the old head, and becomes the head itself. That is why the values come out in the opposite order. It works like a **stack**, a pile where the last one in is the first one out.",
        ),
        *parts,
        draw.cost("O(1)", "`push`, `pop`, `head` and `len` touch only the first node or the counter. Walking through the whole list, or reversing it, takes `O(n)`.", "O(n)", "`n` is the number of values. Each has one node."),
        draw.remember(
            "**Push at the head:** first link the new node to the old head, then move the head. The other way round, the chain is lost.",
            "**`None` marks the end.**",
            "**Pushing a list into a new one turns it around.**",
        ),
    ]
