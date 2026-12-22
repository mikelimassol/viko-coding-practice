def dry_run(preorder, inorder):
    answer = tree_from_traversals(list(preorder), list(inorder))

    def node(data):
        return SimpleNamespace(val=data["v"], left=node(data["l"]), right=node(data["r"])) if data else None

    first, second = ["m", "c", "a", "e", "t", "p"], ["a", "c", "e", "m", "p", "t"]
    built, steps = trace(lambda: tree_from_traversals(list(first), list(second)), "left_inorder, right_inorder = inorder[:index], inorder[index+1:]")
    figures = []
    for now in steps:
        inside = now.inorder
        figures.append(
            draw.row(
                f"First in preorder: {now.value}. So it is at the top of this part. Find it in inorder",
                draw.cells(inside, "plain", blue=range(now.index), green=[now.index], amber=range(now.index + 1, len(inside))),
                result=f"left: {', '.join(inside[: now.index]) or 'nothing'}; right: {', '.join(inside[now.index + 1 :]) or 'nothing'}",
            )
        )
    small = draw.text("Both lists are empty, so there is no top, and the tree is empty: `{}`.") if not preorder else draw.text(f"There is only {preorder[0]}. It is the top, and nothing is left for the two sides.")
    return answer, [
        draw.idea(
            "The same tree was written down twice, in two orders. **Preorder** writes the top first, then the left side, then the right side. **Inorder** writes the left side, then the top, then the right side.",
            "Together they are enough. Preorder tells us **who is at the top**: the first one. Inorder tells us **who is on which side**: everything before the top is on the left, everything after it on the right. Then both sides are the same problem again, only smaller.",
        ),
        draw.section("1. This sample", small, draw.code(f"return {answer}"), code="if not preorder:\n    return {}"),
        draw.section(
            "2. A larger example of our own",
            draw.row("preorder", draw.cells(first, "grey")),
            draw.row("inorder", draw.cells(second, "grey")),
            *figures,
            draw.legend(green="The top", blue="Left side", amber="Right side"),
            draw_tree("The tree", node(built), lambda item: draw.cell(item.val, "green")),
            code=draw.block("value = preorder.pop(0)", "return {'v': value, 'l': left, 'r': right}"),
        ),
        draw.cost("O(n²)", "`n` is the number of nodes. Each call searches in lists, and `idx in left_inorder` walks through a list for every item. In a tree like a long line, it is even slower. A dictionary with the position of each item would make it `O(n)`.", "O(n²)", "Each call makes new, shorter lists. In a tree like a long line, they add up."),
        draw.remember(
            "**Preorder says who, inorder says where.**",
            "**All values must be different,** or the top could not be found in inorder.",
            "**Check the input first:** same length, same values, no repeats. Each has its own error.",
        ),
    ]
