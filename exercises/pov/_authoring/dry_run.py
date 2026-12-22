def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    tree = step.names["tree"]
    call = script[-1]["run"]
    path = "path_to" in call
    names = call.split("'")
    start = names[1]
    end = names[3] if path else None

    def picture(label, root, **tones):
        colours = {name: tone for tone, labels in tones.items() for name in labels}
        return draw_branches(label, root, lambda item: item.children, lambda item: draw.cell(item.label, colours.get(item.label, "grey")))

    steps = []
    reordered, _ = trace(
        lambda: tree.from_pov(start),
        "if from_node == tree.label:",
        see=lambda now: steps.append(picture(f"{now.tree.label} at the top" + (f": this is what we want" if now.tree.label == start else f": not {start}, so try each of its neighbours"), now.tree, **{"green" if now.tree.label == start else "amber": [now.tree.label]})),
    )
    parts = [
        draw.section(
            f"1. Bring {start} to the top",
            picture("The tree at the start", tree, blue=[start]),
            *steps,
            draw.legend(green="Found", amber="At the top now", blue="We want this one at the top"),
            draw.text("One step to a child turns one line around: take the child out of the old tree, and hang what is left of the old tree below the child. `add` and `remove` work on copies, so the first tree is not changed."),
            code=draw.block("def from_pov(self, from_node):"),
        )
    ]
    if path:
        parts.append(
            draw.section(
                f"2. Walk down to {end}",
                picture("The way", reordered, green=answer[0]),
                draw.text(f"Now {start} is at the top, so the way to {end} only goes down. At each level, go into the child whose part holds {end}."),
                draw.row("path", draw.cells(answer[0], "green"), joiner="→"),
                draw.code(f"return {answer[0]}"),
                code=draw.block("while path[-1] != to_node:"),
            )
        )
    else:
        parts.append(draw.section("2. The answer", draw.text("The test compares our tree with the expected one. The order of the children doesn't matter, because the comparison sorts them."), draw.code(f"tree.from_pov({start!r}) == expected: {answer[0]}")))
    return answer, [
        draw.idea(
            "A tree is just nodes with lines between them. Which one is at the top is our choice. Imagine picking up the tree at another node: everything else hangs down from there, but the lines are the same.",
            "The code moves the top **one step at a time**. It starts with the old top and tries its neighbours, then their neighbours, until the wanted node is at the top. Trying the nearest first is called *breadth-first*.",
        ),
        *parts,
        draw.cost("O(n²)", "`n` is the number of nodes. For each node we try, the tree is copied, and a copy takes `n` steps. A solution that only turns the lines on the way around would need `O(n)`.", "O(n²)", "Many copies can be waiting at the same time."),
        draw.remember(
            "**Changing the top only turns the lines on the way** between the old top and the new one.",
            "**The way between two nodes:** put one at the top, and walk down to the other.",
            "**Copy before you change,** if somebody else still needs the old tree.",
        ),
    ]
