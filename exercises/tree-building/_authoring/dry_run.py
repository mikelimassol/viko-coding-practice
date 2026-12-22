def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    records = step.names["records"]
    own = [Record(3, 1), Record(0, 0), Record(5, 2), Record(1, 0), Record(4, 2), Record(2, 0)]
    figures = []

    def see(now):
        done = {number for number in now.ordered_id if number < now.record_id}
        parent = now.parent_dict[now.record_id]
        copy = lambda: draw_branches(
            f"{now.record_id} is the root" if now.record_id == 0 else f"{now.record_id} goes below {parent}",
            now.node_dict[0],
            lambda node: node.children,
            lambda node: draw.cell(node.node_id, "amber" if node.node_id == parent else "grey"),
        )
        if now.record_id == 0:
            figures.append(draw_branches("0 is the root, the top of the tree", now.node_dict[0], lambda node: [], lambda node: draw.cell(0, "green")))
            return
        parent_node = now.node_dict[parent]
        new = now.node_dict[now.record_id]
        figures.append(
            draw_branches(
                f"{now.record_id} goes below {parent}",
                now.node_dict[0],
                lambda node: [*node.children, new] if node is parent_node else node.children,
                lambda node: draw.cell(node.node_id, "green" if node is new else "amber" if node is parent_node else "grey"),
            )
        )

    trace(lambda: BuildTree(own), "if record_id == root_id:", see=see)
    if records:
        this = [draw.text("There is one record, number 0, and it names itself as its parent. That marks it as the root, and it has no children."), draw.table(["Check", "Answer"], [[line["run"], value] for line, value in zip([s for s in script if s["check"]], answer)])]
    else:
        this = [draw.text("There are no records, so the loop never runs, and `root` stays `None`."), draw.code("return None")]
    return answer, [
        draw.idea(
            "Each record says only two things: its own number, and the number of its parent. From that we build the tree.",
            "Make **all the nodes first**, and keep them in a dictionary by number. Then hang each node below its parent. Because both are in the dictionary already, it takes one step, whatever the order of the records.",
        ),
        draw.section("1. This sample", *this, code="root_id = 0\nroot = None"),
        draw.section(
            "2. A larger example of our own",
            draw.table(["Record", "Parent"], [[record.record_id, record.parent_id] for record in own]),
            draw.text("The records come in any order. The numbers are sorted first, so the children end up in order too."),
            *figures,
            draw.legend(green="Added now", amber="Its parent", grey="Already in the tree"),
            code=draw.block("for index, record_id in enumerate(ordered_id):"),
        ),
        draw.section(
            "3. Find wrong records",
            draw.text("The numbers must be 0, 1, 2 and so on without a gap: that is the check `index != record_id`. A parent must have a smaller number than its child. That also makes a circle impossible."),
            code=draw.block("def validate_record(record):"),
        ),
        draw.cost("O(n log n)", "`n` is the number of records. Sorting is the slowest step. All the rest takes one step for each record.", "O(n)", "There is one node for each record, and two dictionaries."),
        draw.remember(
            "**First make all the nodes, then connect them.**",
            "**A dictionary from number to node** finds every parent at once.",
            "**`enumerate` finds gaps:** in a list without gaps, each number is equal to its position.",
        ),
    ]
