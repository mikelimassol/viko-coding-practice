def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer):
        lst = step.names["lst"]
        values = [value for value, _, _ in lst]
        notes = {}
        if values:
            notes[0] = "head"
            notes[len(values) - 1] = "head, tail" if len(values) == 1 else "tail"
        call = step.line.removeprefix("lst = ").removeprefix("lst.")
        reasons = {
            "push(": "add a node after the tail",
            "pop(": "take the tail off. The one before it becomes the tail",
            "unshift(": "add a node in front of the head",
            "shift(": "take the head off. The next one becomes the head",
            "delete(": "find it, then tie its two neighbours together",
            "len(": "read the counter",
            "LinkedList(": "nothing in it, so head and tail are None",
        }
        why = next(text for part, text in reasons.items() if call.startswith(part))
        changed = [len(values) - 1] if call.startswith("push") else [0] if call.startswith("unshift") else []
        figures.append(draw.row(f"{call}: {why}", draw.cells(values, "blue", notes, green=changed), joiner="⇄", result=f"returns {step.value}" if step.value is not None else ""))
    used = " ".join(line["run"] for line in script)
    blocks = []
    if "lst.push" in used:
        blocks.append(("Add at the end", "def push(self, value):", "The new node and the old tail have to know each other, so two links are set. Only then does `tail` move on."))
    if "lst.unshift" in used:
        blocks.append(("Add at the front", "def unshift(self, value):", "The same as `push`, seen in a mirror: the new node and the old head get to know each other, and `head` moves."))
    if "lst.delete" in used:
        blocks.append(("Take one out of the middle", "def delete(self, to_delete):", "Each neighbour gets a new link past the node. If there is no neighbour on one side, the node was the head or the tail, and that one moves instead."))
    elif "lst.shift" in used:
        blocks.append(("Take from the front", "def shift(self):", "The next node becomes the head, and forgets the node before it. If there was only one node, head and tail are both `None` again."))
    elif "lst.pop" in used:
        blocks.append(("Take from the end", "def pop(self):", "The node before the tail becomes the tail, and forgets the node after it. If there was only one node, head and tail are both `None` again."))
    title, code, text = blocks[0]
    parts = [draw.section("1. Follow the calls", *figures, draw.legend(blue="In the list", green="Just added"), draw.text(text), code=draw.block(code))]
    for number, (title, code, text) in enumerate(blocks[1:], start=2):
        parts.append(draw.section(f"{number}. {title}", draw.text(text), code=draw.block(code)))
    return answer, [
        draw.idea(
            "In a **doubly linked list**, each node knows its value, the node after it (`succeeding`) and the node before it (`prev`). The list itself only remembers both ends: `head` and `tail`.",
            "That makes both ends quick to change: a few links are set, and nothing has to move up, unlike in a Python list.",
        ),
        *parts,
        draw.section(f"{len(parts) + 1}. The answers", draw.table(["Call", "Answer"], [[line["run"], value] for line, value in zip([s for s in script if s["check"]], answer)])),
        draw.cost("O(1)", "Adding and taking off at either end sets a few links, however long the list is. Only `delete` has to search, which takes `O(n)`.", "O(n)", "`n` is the number of values. Each has a node with two links."),
        draw.remember(
            "**Every change sets links in both directions.** Forgetting one is the usual mistake.",
            "**Check the ends:** an empty list, and a list with one node.",
            "**Keep a counter** for the length, or `len` would have to walk through the list.",
        ),
    ]
