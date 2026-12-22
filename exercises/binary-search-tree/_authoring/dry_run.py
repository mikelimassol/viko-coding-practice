def dry_run(script):
    answer = []
    for _ in play(script, answer):
        pass
    call = script[-1]["run"]
    values = ast.literal_eval(call[call.index("([") + 1 : call.index("])") + 1])
    tree, figures = BinarySearchTree([]), []

    def picture(label, passed=(), new=None):
        return draw_tree(label, tree.root, lambda node: draw.cell(node.data, "green" if node.data == new else "amber" if node in passed else "grey"))

    for value in values:
        _, steps = trace(lambda: tree.add(value), "if data <= cur_node.data:")
        passed = [now.cur_node for now in steps]
        ways = [f"{value} {'≤' if value <= node.data else '>'} {node.data}, so {'left' if value <= node.data else 'right'}" for node in passed]
        figures.append(picture(f"Add {value}: " + ("; ".join(ways) if ways else "the first value is the root, the top of the tree"), passed, value))
    parts = [
        draw.section(
            "1. Add the values",
            *figures,
            draw.legend(green="Just added", amber="Compared on the way", grey="Other nodes"),
            code=draw.block("while not inserted:"),
        )
    ]
    if "sorted_data" in call:
        parts.append(
            draw.section(
                "2. Read them in order",
                draw.text("For each node: first everything on the left, which is smaller, then the node itself, then everything on the right. This is called **in-order**."),
                draw.row("Collected from left to right", draw.cells(answer[0], "green"), joiner="→"),
                draw.code(f"return {answer[0]}"),
                code=draw.block("def _inorder_traverse(self, node, elements):"),
            )
        )
    else:
        parts.append(draw.section("2. The answer", draw.text("The test compares the text of our tree with the text of the expected one."), draw.code(f"str(tree.data()) = {str(tree.data())!r}"), draw.code(f"the same: {answer[0]}")))
    return answer, [
        draw.idea(
            "In a **binary search tree**, everything on the left of a node is smaller or equal, and everything on the right is larger. This holds for every node, not only for the top.",
            "So to find the place for a new value, ask one question at each node: smaller or larger? Then go left or right, until there is a free place.",
        ),
        *parts,
        draw.cost("O(depth)", "Adding a value takes one step for each level. If the tree is well balanced, that is about `log n` for `n` values. If the values come in sorted, the tree becomes one long line, and it is `O(n)`.", "O(n)", "There is one node for each value."),
        draw.remember(
            "**Smaller to the left, larger to the right.**",
            "**In-order gives the values sorted.**",
            "**These values are texts,** so `'10'` comes before `'9'`. Numbers would have to be turned into `int` first.",
        ),
    ]
