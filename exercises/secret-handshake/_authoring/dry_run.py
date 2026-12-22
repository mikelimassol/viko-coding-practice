def dry_run(binary_str):
    answer = commands(binary_str)

    def picture(text):
        notes = dict(enumerate(["reverse?", *GESTURES]))
        on = [i for i, c in enumerate(text) if c == "1"]
        actions = [GESTURES[i - 1] for i in on if i]
        figures = [draw.row(f"{text}: what each digit means", draw.cells(text, "grey", notes, green=[i for i in on if i], amber=[0] if text[0] == "1" else []))]
        figures.append(draw.row("Chosen, from left to right", draw.cells(actions, "green")))
        figures.append(draw.row("The first digit is 1, so keep this order" if text[0] == "1" else "The first digit is 0, so turn the list around", draw.cells(commands(text), "blue")))
        return figures

    own = "10011" if binary_str[0] == "0" else "00011"
    return answer, [
        draw.idea(
            "Each digit is a **switch**. Four of them stand for a gesture, and the first one says whether the order is turned around.",
            "The digits are read from right to left: wink belongs to the last one. The list `GESTURES` is written the other way round, from left to right, so that it lines up with the digits.",
        ),
        draw.section(
            "1. Read the switches",
            *picture(binary_str),
            draw.code(f"return {answer}"),
            draw.text(f"An example of our own with the reverse switch on, `{own}`:"),
            *picture(own),
            draw.legend(green="On", amber="Reverse is on", grey="Off"),
            draw.text("`GESTURES` starts at the end of the handshake. So the normal order needs a turn, `[::-1]`, and the reversed order is the one we already have."),
            code=draw.block("def commands(binary_str):"),
        ),
        draw.cost("O(1)", "There are always five digits.", "O(1)", "At most four gestures are returned."),
        draw.remember(
            "**`first, *rest = items`** takes the first item apart from the others.",
            "**`zip` pairs up names and switches,** and `if bit` keeps those that are on.",
            "**Line the data up with the input,** and the code gets short.",
        ),
    ]
