def dry_run(entrance, kept):
    figures = []

    def box(tones):
        return lambda node: draw.cell(node.val, tones.get(id(node), "grey"), note="kept" if node.val in kept else "")

    before = draw_tree("The plan at the start", entrance, box({}))
    done = {}

    def see(now):
        hall = now.hall
        turned = hall.val not in now.kept
        done[id(hall)] = "green"
        if hall.left is None and hall.right is None:
            return
        why = "swap its two sides" if turned else "it is kept, so its sides stay"
        figures.append(draw_tree(f"Hall {hall.val}: {why}", entrance, box({**done, id(hall): "amber"})))

    answer, _ = trace(lambda: mirror_floor_plan(entrance, kept), "mirror(hall.left)", see=see)
    values, waiting = [], [answer]
    for node in waiting:
        values.append(node.val if node else None)
        if node:
            waiting += [node.left, node.right]
    while values and values[-1] is None:
        values.pop()
    return answer, [
        draw.idea(
            "To mirror a tree, swap left and right **at every hall**. Each swap moves the whole part below it along.",
            "Then do the same in both parts. The function calls itself for that (**recursion**). Halls in `kept` are not swapped, but the halls below them still have to be visited.",
        ),
        draw.section(
            "1. Swap hall by hall",
            before,
            *figures,
            draw.legend(amber="This hall", green="Done", grey="Still to come"),
            draw.text("Halls with nothing below them are left out here, because swapping two empty sides changes nothing."),
            code=draw.block("def mirror(hall):"),
        ),
        draw.section("2. The answer", draw.text("The plan itself is changed, so we return the same entrance."), draw.code(f"return tree {values}")),
        draw.cost("O(n)", "`n` is the number of halls. Each is visited once. `kept` is turned into a set, so asking whether a hall is in it takes one step.", "O(depth + k)", "One open call for each level, and the set with the `k` kept halls."),
        draw.remember(
            "**Swap two values in Python:** `a, b = b, a`.",
            "**Mirror a tree = swap at every node.**",
            "**Skipping the swap is not skipping the part below.** A `return` there would be the mistake.",
        ),
    ]
