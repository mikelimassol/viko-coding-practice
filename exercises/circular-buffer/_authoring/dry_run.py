def dry_run(script):
    answer, figures = [], []

    def ring(buffer):
        notes = {}
        for name, at in (("read", buffer.read_point), ("write", buffer.write_point)):
            notes[at] = f"{notes[at]}, {name}" if at in notes else name
        return [draw.cell(chr(b) if b else "·", "blue" if b else "grey", note=notes.get(i, "")) for i, b in enumerate(buffer.buffer)]

    for step in play(script, answer):
        buffer = step.names["buf"]
        call = step.line.removeprefix("buf = ").removeprefix("buf.")
        if call.startswith("write"):
            why = "put it at the write point, and move that point on"
        elif call.startswith("overwrite"):
            why = "the buffer is full, so replace the oldest item. Both points move on"
        elif call.startswith("read"):
            why = "take the item at the read point, and move that point on"
        elif call.startswith("clear"):
            why = "empty all the places. The points can stay where they are"
        else:
            why = "all places are empty, and both points are at 0"
        figures.append(draw.row(f"{call}: {why}", ring(buffer), result=f"returns {step.value!r}" if call.startswith("read") else ""))
    size = len(buffer.buffer)
    return answer, [
        draw.idea(
            "A circular buffer has a fixed number of places. The item that went in first comes out first. Moving all the items up after each read would be slow, so **the items stay and two points move**: one says where to read next, the other where to write next.",
            "After the last place, a point goes back to the first, as if the places stood in a circle. The remainder of a division does that: `(point + 1) % size`.",
        ),
        draw.section(
            "1. Move the points",
            *figures,
            draw.legend(blue="In use", grey="Empty"),
            draw.text(f"With {size} place{'s' if size > 1 else ''}, the points go " + (" → ".join(str(i % size) for i in range(size + 1))) + " and round again."),
            code=draw.block("def write(self, data):") + "\n...\n" + draw.block("def read(self):"),
        ),
        draw.section(
            "2. When it is full",
            draw.text("`write` refuses with an error. `overwrite` replaces the oldest item instead. Then the next one is the oldest, so the read point has to move too."),
            draw.table(["Read", "Got"], [[number, value] for number, value in enumerate(answer, start=1)]),
            code=draw.block("def overwrite(self, data):"),
        ),
        draw.cost("O(n)", "`n` is the number of places. The reading and writing itself takes one step, but `all(self.buffer)` and `any(self.buffer)` may look at every place. Counting the items in use would make it `O(1)`.", "O(n)", "There is one byte for each place, and it never grows."),
        draw.remember(
            "**Move the points, not the items.**",
            "**`% size`** makes a point go round.",
            "**0 marks an empty place** here, so this buffer can't store the character with number 0.",
        ),
    ]
