def dry_run(boxes, depth):
    answer, notes = trace(
        lambda: nested_box_layouts(boxes, depth),
        "if unopened == 0 and level == 0:",
        see=lambda now: (now.layout, now.unopened, now.level),
    )
    steps = [
        (list(layout[:-1]), draw.cell(layout[-1], "green" if not unopened and not level else "blue", note="done" if not unopened and not level else f"{level} open"))
        for layout, unopened, level in notes
        if layout
    ]
    rows = [[layout or "(nothing)", unopened, level, "yes" if unopened and level < depth else "no", "yes" if level else "no"] for layout, unopened, level in notes[: 2 * boxes + 1]]
    return answer, [
        draw.idea(
            f"Write the layout sign by sign. At each point, there are at most two choices: **open** a box or **close** one. With {boxes} boxes, a layout has {2 * boxes} signs.",
            f"Two rules make sure that only correct layouts come out. Open a box only if there is one left and we are less than {depth} deep. Close one only if one is open. So nothing has to be checked at the end.",
        ),
        draw.section(
            "1. Which signs are allowed?",
            draw.text("This is the way to the first layout:"),
            draw.table(["So far", "Boxes left", "Open now", "May open?", "May close?"], rows),
            code='if unopened > 0 and level < depth:\n...\nif level > 0:',
        ),
        draw.section(
            "2. Follow both choices",
            draw_choices("Each way down is one layout", steps),
            draw.legend(green="A finished layout", blue="On the way"),
            draw.text("`layout + \"[\"` makes a new string, so nothing has to be undone after the call. `[` comes first, and that gives the layouts in sorted order."),
            code=draw.block("def draw(layout, unopened, level):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(4ⁿ)", "`n` is the number of boxes. There are 2n signs with at most two choices each, which is 4 × 4 × 4 … at most. The two rules leave far fewer.", "O(n)", "One open call for each sign. The answers come on top."),
        draw.remember(
            "**Correct brackets → never close more than you have opened.**",
            "**Rules before the choice** are better than a check at the end.",
            "**Strings can't change,** so passing `layout + \"[\"` needs no undo.",
        ),
    ]
