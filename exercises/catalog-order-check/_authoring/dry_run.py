def dry_run(catalog):
    figures, checked = [], {}

    def see(now):
        node = now.node
        if node is None:
            return
        low, high = now.lowest, now.limit
        fine = (low is None or node.val >= low) and (high is None or node.val < high)
        rule = " and ".join([f"at least {low}"] * (low is not None) + [f"below {high}"] * (high is not None)) or "anything"
        checked[id(node)] = "green" if fine else "red"
        figures.append(
            draw_tree(
                f"{node.val} {'must be' if rule != 'anything' else 'can be'} {rule}: " + ("fine" if fine else "it is not, so stop"),
                catalog,
                lambda other: draw.cell(other.val, checked.get(id(other), "grey"), note="now" if other is node else ""),
            )
        )

    answer, _ = trace(lambda: catalog_order_check(catalog), "if node is None:", see=see)
    return answer, [
        draw.idea(
            "In a **binary search tree**, everything on the left of a number is smaller, and everything on the right is at least as large. It is a common mistake to compare each number only with its two children. A number deep down can be right for its parent and wrong for the one at the top.",
            "So each number gets a **range** from above. Going left, the number we come from is the new limit. Going right, it is the new lowest value. The other end of the range stays.",
        ),
        draw.section(
            "1. Check each number against its range",
            *figures,
            draw.legend(green="In its range", red="Out of its range", grey="Not checked"),
            code=draw.block("def fits(node, lowest, limit):"),
        ),
        draw.section("2. The answer", draw.text("An empty place is always fine. `and` stops at the first `False`, so the rest is not looked at any more."), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of nodes. Each is checked at most once.", "O(depth)", "Python remembers the open calls, one for each level."),
        draw.remember(
            "**Pass a range down,** and don't compare only with the parent.",
            "**`None` means no limit yet.** That is safer than a very large number.",
            "**Equal numbers belong to the right here:** `>=` on one side, `<` on the other.",
        ),
    ]
