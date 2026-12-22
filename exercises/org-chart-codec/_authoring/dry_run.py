def dry_run(script):
    answer, chart = [], None
    for step in play(script, answer):
        chart = step.names.get("chart")
    codec = OrgChartCodec()
    text, parts = trace(lambda: codec.encode(chart), "return", see=lambda now: list(now.parts) if now.function == "encode" else None)
    pieces = next(filter(None, parts))
    written = [[piece, "nobody here" if piece == "-" else f"{piece.split(':', 1)[1]}, a name with {piece.split(':', 1)[0]} characters"] for piece in pieces]
    _, reads = trace(lambda: codec.decode(text), "position = end", "return None", see=lambda now: now.position)
    figures = []
    for at, piece in enumerate(pieces):
        what = "a dash, so nobody is here. Go back" if piece == "-" else f"read {piece.split(':', 1)[0]}, then take exactly that many characters. Next come the left and the right part"
        figures.append(draw.row(f"Position {len(''.join(pieces[:at]))}: {what}", draw.cells(pieces, "grey", blue=range(at), green=[at])))
    return answer, [
        draw.idea(
            "To save a chart as text, we need a fixed order: first the **person**, then everything on the left, then everything on the right. A missing person is written too, as a dash. Without the dashes, we could not tell where a part ends.",
            "A name can hold any character, even a comma or a dash. So write its **length** first: `3:Ann`. When reading, we take exactly that many characters, whatever they are.",
        ),
        draw.section(
            "1. Write the chart",
            *([draw_tree("The chart", chart, lambda node: draw.cell(node.val, "blue"))] if chart else [draw.text("The chart is empty: there is no boss.")]),
            draw.table(["Written", "Meaning"], written),
            draw.code(f"text = {text!r}"),
            code=draw.block("def encode(self, boss):"),
        ),
        draw.section(
            "2. Read it back",
            *figures,
            draw.legend(green="Read now", blue="Done", grey="Still to come"),
            draw.text("`position` is shared by all the calls. When a left part is finished, it stands exactly where the right part begins."),
            draw.text("Reading gives back the same chart that was written."),
            *([draw_tree("decode(encode(chart))", chart, lambda node: draw.cell(node.val, "green"))] if chart else [draw.code("return None")]),
            code=draw.block("def decode(self, text):"),
        ),
        draw.cost("O(n)", "`n` is the length of the text. Each character is written once and read once.", "O(n)", "The text itself, and the pieces it is put together from."),
        draw.remember(
            "**Write the empty places too,** and one order is enough to rebuild the tree.",
            "**Length first** is safer than a separator, which could be part of a name.",
            "**Collect pieces in a list and `join` them.** Adding to a string again and again copies it each time.",
        ),
    ]
