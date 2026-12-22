def dry_run(boss, first, second):
    counts, figures = {}, []

    def see(now):
        if now.function != "count_wanted" or now.node is None:
            return
        node = now.node
        counts[id(node)] = now.result
        own = f", and {node.val} is wanted" if node.val in (first, second) else ""
        found = ": this is the common manager" if now.below == 2 and now.manager == node.val else ""
        figures.append(
            draw_tree(
                f"{node.val}: {now.below} below{own}{found}",
                boss,
                lambda other: draw.cell(
                    other.val,
                    "green" if now.manager == other.val else "amber" if other.val in (first, second) else "blue" if id(other) in counts else "grey",
                    note=f"count {counts[id(other)]}" if id(other) in counts else "",
                ),
            )
        )

    answer, _ = trace(lambda: common_manager(boss, first, second), "return", see=see)
    return answer, [
        draw.idea(
            f"We look for the lowest person who has both {first} and {second} below them. So ask everybody: **how many of the two are in your part of the chart?**",
            "The answers come from the bottom. Each person adds the counts of both sides, and adds one more if they are wanted themselves. The first person with **2 below them** is the lowest common manager.",
        ),
        draw.section(
            "1. Count from the bottom to the top",
            *figures,
            draw.legend(amber="The two people", green="The common manager", blue="Counted", grey="Not counted yet"),
            draw.text("People who are lower are finished earlier. So the first match is the lowest one, and `manager is None` keeps everybody above from replacing it."),
            code=draw.block("def count_wanted(node):"),
        ),
        draw.section("2. The answer", draw.text("Only the people *below* count. So nobody is their own manager, even if one of the two works for the other."), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of people. Each is counted once.", "O(depth)", "Python remembers the open calls, one for each level."),
        draw.remember(
            "**Ask both sides first, then decide.** That order is called post-order, and it works from the bottom up.",
            "**This is the lowest common ancestor (LCA),** a very common interview question.",
            "**Read carefully:** may a person be their own manager? Here not.",
        ),
    ]
