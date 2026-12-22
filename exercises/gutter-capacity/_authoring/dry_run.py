def dry_run(heights):
    answer, steps = trace(lambda: gutter_capacity(heights), "total += depth", "return [total, section]")
    figures, water, total = [], ["?"] * len(heights), 0
    for now in steps[:-1]:
        at, height = now.position, heights[now.position]
        water[at] = now.depth
        total += now.depth
        from_left = now.left > at
        wall = now.left_wall if from_left else now.right_wall
        figures.append(
            draw.row(
                f"Position {at}, from the {'left' if from_left else 'right'}: the highest wall on this side is {wall}",
                draw.cells(
                    heights,
                    "grey",
                    {i: f"water {w}" for i, w in enumerate(water) if w != "?"},
                    green=[i for i, w in enumerate(water) if w != "?"],
                    blue=[at],
                ),
                result=f"{wall} - {height} = {now.depth} deep, total = {total}",
            )
        )
        figures.append(draw.code(f"left_wall = {now.left_wall}, right_wall = {now.right_wall}, next: left = {now.left}, right = {now.right}"))
    return answer, [
        draw.idea(
            "Water at one position is held in by a wall on its left and a wall on its right. It can only rise as high as the **lower** of the two highest walls. So the depth is: lower wall minus the height of the ground here.",
            "Two **pointers** (positions we move) start at both ends and walk towards each other. We always work on the side with the lower wall. There the water level is already certain: the other side has a wall at least as high, whatever lies in between.",
        ),
        draw.section(
            "1. Close in from both ends",
            *figures,
            draw.legend(blue="This position", green="Done", grey="Not looked at yet"),
            code=draw.block("while left <= right:"),
        ),
        draw.section(
            "2. The answer",
            draw.table(["Position", "Height", "Water"], [[i, h, w] for i, (h, w) in enumerate(zip(heights, water))]),
            draw.text(
                f"The total is {answer[0]}, and the deepest place is position {answer[1]}. If two places are equally deep, the first one counts."
                if answer[0]
                else "No place holds water, so there is no deepest one: `None`."
            ),
            draw.code(f"return {answer}"),
        ),
        draw.cost(
            'O(n)',
            '`n` is the number of positions. Every round moves one of the two pointers one step inwards, so there are n rounds.',
            'O(1)',
            'Only a few numbers are kept: two pointers, two walls, the total and the deepest place.',
        ),
        draw.remember(
            "**The lower wall decides** how high the water can stand.",
            "**Move the pointer on the lower side**, because nothing further in can change its water level.",
            "**First raise the wall, then subtract the height.** So the depth can never be negative.",
        ),
    ]
