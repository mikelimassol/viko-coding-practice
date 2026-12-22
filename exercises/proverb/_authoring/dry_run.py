def dry_run(script):
    answer = []
    for step in play(script, answer):
        items = step.names["input_data"]

    def picture(words):
        lines = proverb(*words, qualifier=None)
        pairs = [draw.row(line, draw.cells(words, "grey", {i: "element_1", i + 1: "element_2"}, blue=[i], green=[i + 1])) for i, line in enumerate(lines[:-1])]
        return [*pairs, draw.row(lines[-1], draw.cells(words, "grey", {0: "rhyme_items[0]"}, amber=[0]))]

    own = ["nail", "shoe", "horse"]
    if items:
        shown = [draw.text("One word has no neighbour, so there are no pairs. Only the last line is left."), *picture(items)]
    else:
        shown = [draw.text("There are no words here, so `not rhyme_items` is true, and the function returns an empty list at once. Without that check, `rhyme_items[0]` would fail.")]
    return answer, [
        draw.idea(
            "Every line of the proverb joins **two neighbours** of the list: *For want of a nail the shoe was lost.* The last line goes back to the first word.",
            "The star in `*rhyme_items` collects all the words that were passed into one tuple.",
        ),
        draw.section("1. The empty list", draw.text("This has to be asked first."), code=draw.block("if not rhyme_items:")),
        draw.section(
            "2. One line for each pair of neighbours",
            *shown,
            draw.text("A longer example of our own shows the pairs:"),
            *picture(own),
            draw.legend(blue="element_1", green="element_2", amber="The first word, for the last line"),
            draw.text("`rhyme_items[1:]` is the list without its first word. Putting the two lists next to each other with `zip` gives the neighbours."),
            code=draw.block("phrases = [f'For want of a {element_1} the {element_2} was lost.'"),
        ),
        draw.section("3. The answer", draw.text("With a `qualifier`, such as *horseshoe*, it would stand in front of the first word in the last line."), draw.code(f"return {answer[-1]}")),
        draw.cost("O(n)", "`n` is the number of words. Each pair of neighbours gives one line.", "O(n)", "All the lines are kept for the answer."),
        draw.remember(
            "**Neighbours of a list: `zip(items, items[1:])`.**",
            "**`zip` stops at the shorter list,** so the last word needs no special care.",
            "**Ask about the empty list first.**",
        ),
    ]
