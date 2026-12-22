def dry_run(wagons, size):
    def values(node):
        found = []
        while node:
            found.append(node.val)
            node = node.next
        return found

    start = values(wagons)
    rest = len(start) % size
    answer, steps = trace(
        lambda: reverse_in_batches(wagons, size),
        "wagon = last.next",
        "before = last",
        see=lambda now: SimpleNamespace(line=now.line, all=values(now.front.next), last=now.last.val, before=len(values(now.front)) - len(values(now.before)), wagon=now.last.next.val if now.last.next else None),
    )
    figures = []
    batch = 0
    for now, after in zip(steps, [*steps[1:], None]):
        if now.line == "before = last":
            batch += 1
            figures.append(draw.text(f"**Batch {batch} is done.** {now.last} is its last wagon now, and the next batch starts behind it."))
            continue
        moved = after.all.index(now.wagon)
        figures.append(
            draw.row(
                f"Move {now.wagon} to the front of the batch",
                draw.cells(after.all, "grey", {after.all.index(now.last): "last"}, blue=range(rest + batch * size, rest + (batch + 1) * size), green=[moved]),
                joiner="→",
            )
        )
    return answer, [
        draw.idea(
            f"Turn around each group of {size} wagons, without a second train. In a **linked list**, each wagon only knows the next one, so turning means changing these links.",
            "The trick: the first wagon of a batch ends up **last**. Leave it where it is, and move the wagons behind it, one after another, to the front of the batch. After that, the batch is turned around.",
        ),
        draw.section(
            "1. Leave out the wagons that don't fill a batch",
            draw.row(
                f"{len(start)} wagons, batches of {size}: {len(start)} % {size} = {rest} left over" + (", at the front" if rest else ""),
                draw.cells(start, "blue", grey=range(rest)),
                joiner="→",
            ),
            code=draw.block("for _ in range(length % size):"),
        ),
        draw.section(
            "2. Turn each batch around",
            *figures,
            draw.legend(green="Just moved", blue="The batch", grey="Not touched now"),
            draw.text("Three links change for each move: `last` skips the wagon, the wagon points to the front of the batch, and `before` points to the wagon."),
            code=draw.block("for _ in range(length // size):"),
        ),
        draw.section("3. The answer", draw.code("return " + " → ".join(map(str, values(answer))))),
        draw.cost("O(n)", "`n` is the number of wagons. One walk counts them, and then each is moved at most once.", "O(1)", "Only links are changed. There is no second list."),
        draw.remember(
            "**Turn part of a list: move the next one to the front, again and again.**",
            "**Do the links in the right order,** or you lose the rest of the list. First save the way on (`last.next = wagon.next`).",
            "**An extra node in front** gives the first batch something to hang on to.",
        ),
    ]
