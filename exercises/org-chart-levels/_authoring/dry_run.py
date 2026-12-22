LOOP = draw.block("while level:")


def dry_run(boss):
    # The positions level by level, with None for a missing child, as the drawing needs them.
    order, waiting = [], [boss]
    while waiting:
        node = waiting.pop(0)
        order.append(node)
        if node is not None:
            waiting += [node.left, node.right]
    while order and order[-1] is None:
        order.pop()

    levels, steps, done = [], [], []
    level = [boss] if boss is not None else []

    def name(node):
        return "vacant" if node.val == 0 else node.val

    def box(node, following):
        if node is None:
            return None
        tone = "blue" if node in level else "amber" if node in following else "green" if node in done else "grey"
        return draw.cell(name(node), tone, strike=node in level and node.val == 0)

    while level:
        following = [child for node in level for child in (node.left, node.right) if child is not None]
        levels.append([node.val for node in level if node.val != 0])
        steps += [
            draw.text(f"**Level {len(levels)}**"),
            draw.tree("The chart", [box(node, following) for node in order]),
            draw.row(
                "level",
                [draw.cell(name(node), "blue", strike=node.val == 0) for node in level],
                result=[draw.cell("numbers without the vacant ones:"), draw.cell(levels[-1], "blue")],
            ),
            draw.row(
                "The next level: their children, left before right",
                [draw.cell(name(node), "amber") for node in following],
            ),
        ]
        if any(node.val == 0 and (node.left or node.right) for node in level):
            steps.append(draw.text("The vacant position is left out of the numbers, but **its children still count**."))
        steps.append(draw.code(f"levels = {levels}"))
        done += level
        level = following

    return levels, [
        draw.idea(
            "A **tree** is made of nodes. Each node has a value (`val`) and up to two children, `left` and `right`. If there is no child, that side is `None`.",
            "Keep a list with all the nodes of **one level**. Their children, read from left to right, are exactly the next level. Repeat until there are no children left. This way of searching is called *breadth-first*.",
        ),
        draw.section(
            "1. Go down one level at a time",
            draw.legend(blue="This level", amber="Next level", green="Done", grey="Not reached yet"),
            *steps,
            code=LOOP,
        ),
        draw.section(
            "2. No more children",
            draw.text("The next level is empty, so the loop ends."),
            draw.code(f"return {levels}"),
        ),
        draw.cost(
            'O(n)',
            '`n` is the number of positions. Each one is in `level` exactly once, and we look at its two children.',
            'O(n)',
            '`level` holds one whole level, and the widest level can have about half of all the positions.',
        ),
        draw.remember(
            "**One list** holds one whole level.",
            "**Its children**, from left to right, are the next list.",
            "**Filter the numbers, not the nodes**, or you lose the people below a vacant position.",
        ),
    ]
