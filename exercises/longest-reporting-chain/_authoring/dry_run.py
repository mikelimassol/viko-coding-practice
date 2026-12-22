def dry_run(boss):
    counted, figures = {}, []

    def see(now):
        if now.function != "levels" or now.node is None:
            return
        node = now.node
        counted[id(node)] = now.result
        figures.append(
            draw_tree(
                f"{node.val}: chain over {node.val} = {now.left} + 1 + {now.right} = {now.left + 1 + now.right}. Longest so far: {now.longest}",
                boss,
                lambda other: draw.cell(other.val, "amber" if other is node else "green" if id(other) in counted else "grey", note=f"levels {counted[id(other)]}" if id(other) in counted else ""),
            )
        )

    answer, _ = trace(lambda: longest_reporting_chain(boss), "return", see=see)
    return answer, [
        draw.idea(
            "A chain goes up to some person and down again on the other side. So it has one **highest person**. Over that person, the longest chain has all the levels on the left, the person, and all the levels on the right.",
            "So each person needs to know **how many levels** each side has. These numbers come from the bottom: a person has one level more than their deeper side.",
        ),
        draw.section(
            "1. From the bottom to the top",
            *figures,
            draw.legend(amber="This person", green="Finished", grey="Not finished yet"),
            draw.text("The function gives the number of levels to the person above. The longest chain is kept outside, in `longest`."),
            code=draw.block("def levels(node):"),
        ),
        draw.section("2. The answer", draw.text("The longest chain doesn't have to go through the boss. That is why every person is checked."), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of people. Each is visited once.", "O(depth)", "Python remembers the open calls, one for each level."),
        draw.remember(
            "**Longest path in a tree = levels on the left + levels on the right,** for the best highest node. It is called the *diameter*.",
            "**Return one thing, note another:** the levels go up, the longest chain is kept outside.",
            "**Count people or steps?** Here people, so `+ 1` for the one in the middle.",
        ),
    ]
