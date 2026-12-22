def dry_run(old, new):
    answer = matching_org_charts(old, new)
    rows, wrong, number = [], set(), 0

    def walk(one, two, place):
        if one is None and two is None:
            return
        differs = one is None or two is None or one.val != two.val
        if differs:
            wrong.update(id(node) for node in (one, two) if node)
        rows.append([place, one.val if one else "nobody", two.val if two else "nobody", "1" if differs else "0"])
        walk(one and one.left, two and two.left, "top" * (not place) + (f"{place}, " if place != "top" else "") + "left")
        walk(one and one.right, two and two.right, (f"{place}, " if place != "top" else "") + "right")

    walk(old, new, "top")

    def box(node):
        return draw.cell(node.val, "red" if id(node) in wrong else "green")

    return answer, [
        draw.idea(
            "Lay one chart on top of the other, and count the places where they differ: another person, or somebody on one side and nobody on the other.",
            "Walk through both charts **at the same time**, always to the same place. At each place, compare the two people, then do the same for both left sides and both right sides. The function calls itself for that (**recursion**).",
        ),
        draw.section(
            "1. Compare place by place",
            draw_tree("old", old, box),
            draw_tree("new", new, box),
            draw.legend(green="The same in both", red="Different"),
            draw.table(["Place", "old", "new", "Differs"], rows),
            draw.text("If one side is empty, everybody on the other side counts as a difference, all the way down. If `new` is the empty one, the two swap places, so that this case is written only once."),
            code=draw.block("def matching_org_charts(old, new):"),
        ),
        draw.section("2. The answer", draw.code("return " + (" + ".join(row[3] for row in rows) or "0") + f" = {answer}")),
        draw.cost("O(n)", "`n` is the number of people in both charts. Each place is visited once.", "O(depth)", "Python remembers the open calls, one for each level."),
        draw.remember(
            "**Two trees → walk through both at once.**",
            "**First the empty cases:** both empty, one empty, none empty.",
            "**`True` counts as 1,** so `(old.val != new.val)` can simply be added.",
        ),
    ]
