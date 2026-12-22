def dry_run(function, text, rails):
    answer = encode(text, rails) if function == "encode" else decode(text, rails)
    plain = text if function == "encode" else answer
    where = list(fence_pattern(rails, len(text)))
    grid = [[None] * len(text) for _ in range(rails)]
    tones = ["blue", "green", "amber", "red", "grey"]
    for (rail, column), letter in zip(where, plain):
        grid[rail][column] = letter
    rows = [[draw.cell(c or "·", tones[r % 5] if c else "plain") for c in row] for r, row in enumerate(grid)]
    first = draw.section(
        "1. Work out the zigzag",
        draw.text(f"With {rails} rails, the rail numbers go {', '.join(str(r) for r, _ in where[: 2 * rails])} and so on. `cycle` repeats them for ever, and `zip` stops after {len(text)}, the length of the message. Each pair is (rail, position in the message)."),
        draw.code(f"{where[:6]} …"),
        code=draw.block("def fence_pattern(rails, size):"),
    )
    if function == "encode":
        parts = [
            first,
            draw.section(
                "2. Read the fence rail by rail",
                draw.grid("The message in a zigzag, one row for each rail", rows),
                draw.text("Sorting the pairs puts rail 0 first, then rail 1, and so on. Within a rail, the positions stay in order. So sorting **is** reading rail by rail."),
                *(draw.row(f"Rail {r}", draw.cells([c for c in row if c], tones[r % 5])) for r, row in enumerate(grid)),
                draw.code(f"return {answer!r}"),
                code=draw.block("def encode(msg, rails):"),
            ),
        ]
    else:
        order = sorted(where)
        parts = [
            first,
            draw.section(
                "2. Put every letter back in its place",
                draw.text("The secret message holds rail 0 first, then rail 1, and so on. If we sort the pairs, we get the places in exactly that order. So the first letter belongs to the first sorted pair, and so on."),
                draw.row("Each letter, and its position in the message", [draw.cell(letter, tones[rail % 5], note=str(at)) for letter, (rail, at) in zip(text, order)]),
                draw.grid("The fence, filled in rail by rail", rows),
                draw.text("Sorting by the position (`item[1][1]`) gives the message back: follow the zigzag."),
                draw.code(f"return {answer!r}"),
                code=draw.block("def decode(msg, rails):"),
            ),
        ]
    return answer, [
        draw.idea(
            f"The message is written in a zigzag over {rails} rails, and then read rail by rail. You could fill a real grid with dots and letters. But it is enough to know, **for each letter, on which rail it stands**.",
            "Encoding and decoding then need the same list of places. One sorts it to read the letters, the other sorts it to know where they go back.",
        ),
        *parts,
        draw.cost("O(n log n)", "`n` is the length of the message. Sorting the places is the slowest step.", "O(n)", "There is one pair for each letter. A grid would need `O(n × rails)`."),
        draw.remember(
            "**Move positions, not letters.** Once you know the order of the places, both directions are easy.",
            "**Sorting pairs** sorts by the first value, then by the second.",
            "**`cycle`** repeats a pattern for ever. Together with `zip`, it stops in time.",
        ),
    ]
