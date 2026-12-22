def dry_run(iterable):
    def parts(value):
        answer, steps = trace(lambda: flatten(value), "if is_iterable(item) and not isinstance(item, (str, bytes)):", "return flattened")
        figures, open_lists = [], 0
        for now in steps:
            if now.line.startswith("if"):
                nested = isinstance(now.item, (list, tuple))
                what = "a list, so open it and flatten it first" if nested else "None, so leave it out" if now.item is None else "a plain value, so keep it"
                figures.append([f"{'inside ' * open_lists}{now.item!r}", what, now.flattened])
                open_lists += nested
            else:
                open_lists -= 1
        return answer, figures

    answer, rows = parts(iterable)
    own = [1, [2, [3, None]], 4]
    own_answer, own_rows = parts(own)
    first = (
        draw.table(["Item", "What is it?", "flattened before it"], rows)
        if rows
        else draw.text("The list is empty. The loop has nothing to do, and the result is the empty list it started with.")
    )
    return answer, [
        draw.idea(
            "A list can hold other lists, which can hold lists again, to any depth. **Recursion** handles that: a function that calls itself.",
            "For each item there are only two cases. A plain value goes straight into the result. A list is the *same problem, only smaller*, so we give it to `flatten` again and add everything that comes back.",
        ),
        draw.section("1. Go through the items", first, draw.code(f"return {answer}"), code=draw.block("for item in iterable:")),
        draw.section(
            "2. An example with lists inside",
            draw.text(f"This sample has no list inside a list, so here is one of our own: `{own}`."),
            draw.table(["Item", "What is it?", "flattened before it"], own_rows),
            draw.text("*inside* means that we are in a call that was started by another one. Each call has its own `flattened`, which starts empty."),
            draw.code(f"flatten({own}) = {own_answer}"),
        ),
        draw.section(
            "3. Why text is a special case",
            draw.text("`iter(thing)` raises a `TypeError` for something you can't loop over, such as a number. You **can** loop over text, though, and one letter is text again. Without the check for `str`, the recursion would never end."),
            code=draw.block("def is_iterable(thing):"),
        ),
        draw.cost("O(n × d)", "`n` is the number of values and `d` how deep the lists are nested. A value is copied once on each level on its way out.", "O(n)", "The result holds all the values. The open calls add one level each."),
        draw.remember(
            "**Recursion needs a case that ends:** here, a value that is not a list.",
            "**`+=` adds all the items of a list,** `append` would add the list itself.",
            "**`is not None`** keeps a 0. A plain `if item` would throw it away.",
        ),
    ]
