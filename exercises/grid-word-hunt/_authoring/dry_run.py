def dry_run(grid, words):
    finds, left = [], []

    def see(now):
        if now.line == "return":
            if now.function == "grid_word_hunt":
                left.append(now.prefixes)
            return
        finds.append((now.after[""], [cell for cell, letter in now.cells.items() if letter is None] + [now.cell]))

    def tree(label, prefixes, gone=()):
        return draw_branches(
            label,
            ("start", prefixes),
            lambda item: [(letter, below) for letter, below in item[1].items() if letter],
            lambda item: draw.cell(item[0], "green" if "" in item[1] else "blue", note=item[1].get("", "")),
        )

    start = {}
    for word in words:
        node = start
        for letter in word:
            node = node.setdefault(letter, {})
        node[""] = word
    answer, _ = trace(lambda: grid_word_hunt(grid, words), "found.add(after.pop(END))", "return", see=see)
    pictures = [
        draw.grid(f"{word} is found", [draw.cells(line, "grey", green=[column for column in range(len(line)) if (row, column) in way]) for row, line in enumerate(grid)])
        for word, way in finds
    ]
    missing = [word for word in words if word not in answer]
    return answer, [
        draw.idea(
            "Searching the grid once for each word repeats a lot of work. Instead, put all the words into a **trie** (a tree of letters, where words with the same start share the way), and search for all of them at the same time.",
            "From each cell, walk to the neighbours, in all eight directions. But only go on while the letters so far are the **start of some word**. That stops most walks after one or two steps.",
        ),
        draw.section(
            "1. Put the words into a tree of letters",
            tree("The words", start),
            draw.legend(green="A word ends here", blue="On the way"),
            code=draw.block("for word in words:"),
        ),
        draw.section(
            "2. Walk through the grid",
            *pictures,
            draw.legend(green="The letters of the word", grey="Other cells"),
            draw.text("While we follow a word, its cells are set to `None`, so that no cell is used twice. On the way back, the letter is put back. This is called **backtracking**."),
            *([draw.text(f"Not found: {', '.join(missing)}. The letters may be in the grid, but they are not next to each other, or a cell would be needed twice.")] if missing else []),
            code=draw.block("def follow(cell, node):"),
        ),
        draw.section(
            "3. The answer",
            tree("What is left in the tree at the end", left[0]) if left[0] else draw.text("Nothing is left in the tree."),
            draw.text("Words that are found are taken out of the tree, and so are branches that have become empty. So nothing is looked for twice."),
            draw.code(f"return {answer}"),
            code=draw.block("for cell in list(cells):", "return [word for word in words if word in found]"),
        ),
        draw.cost("O(cells × 8ᴸ)", "`L` is the length of the longest word: from each cell, there can be 8 ways on, and again 8 from there. That is the worst case. In practice, most walks stop at once, because no word starts like that.", "O(total)", "`total` is the number of letters in all the words, for the tree."),
        draw.remember(
            "**Many words, one grid → trie and backtracking.**",
            "**Mark, go on, unmark.** The three belong together.",
            "**Diagonal neighbours count here.** Always check this in the task.",
        ),
    ]
