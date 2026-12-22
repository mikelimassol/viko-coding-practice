def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    line = script[-1]["run"]
    tonic = line.split("'")[1]
    scale = Scale(tonic)
    index = scale.chromatic_scale.index(scale.tonic)
    turned = scale.chromatic()
    parts = [
        draw.section(
            "1. Sharps or flats?",
            draw.text(f"The same note can have two names, such as F# and Gb. The key decides which one is used. {tonic} is " + ("in `FLAT_KEYS`, so the flat names (b) are used." if tonic in Scale.FLAT_KEYS else "not in `FLAT_KEYS`, so the sharp names (#) are used.")),
            draw.row("The 12 notes, starting from A", draw.cells(scale.chromatic_scale, "grey")),
            code="self.chromatic_scale = (self.FLAT_CHROMATIC_SCALE if tonic in self.FLAT_KEYS else self.CHROMATIC_SCALE)",
        ),
        draw.section(
            f"2. Turn the list so that it starts at {scale.tonic}",
            draw.row(f"{scale.tonic} is at position {index}. Cut there", draw.cells(scale.chromatic_scale, green=range(index, 12), blue=range(index))),
            draw.row("Swap the two parts", draw.cells(turned, green=range(12 - index), blue=range(12 - index, 12))),
            draw.legend(green=f"From {scale.tonic} to the end: [index:]", blue="What was before it: [:index]"),
            code=draw.block("def _reorder_chromatic_scale(self):"),
        ),
    ]
    if ".interval(" in line:
        steps = line.split("'")[3]
        figures, at = [], 0
        for number, letter in enumerate(steps, start=1):
            size = Scale.ASCENDING_INTERVALS.index(letter) + 1
            figures.append([number, turned[at], letter, size, f"{at} + {size} = {at + size}"])
            at += size
        used = [0]
        for letter in steps[:-1]:
            used.append(used[-1] + Scale.ASCENDING_INTERVALS.index(letter) + 1)
        parts.append(
            draw.section(
                "3. Walk through the scale",
                draw.text("Each letter says how far to go: `m` is 1 note, `M` is 2 and `A` is 3. Their position in `ASCENDING_INTERVALS` plus 1 gives the size of the step."),
                draw.table(["Step", "Take the note", "Letter", "Size", "Next position"], figures),
                draw.row("The notes that were taken", draw.cells(turned, "grey", green=used)),
                draw.text("The last step would arrive at position 12, one after the end of the list. That is the first note again, only higher, so the tonic is added by hand."),
                code=draw.block("for _, interval in enumerate(intervals):") + "\n\npitches.append(self.tonic)",
            )
        )
    parts.append(draw.section(f"{len(parts) + 1}. The answer", draw.code(f"{line} = {answer[-1]}")))
    return answer, [
        draw.idea(
            "Western music has 12 notes that repeat in a circle. A scale starts at one of them, the **tonic**. So first turn the list of 12 notes until the tonic is at the front." + (" Then walk through it in steps of different sizes." if ".interval(" in line else ""),
        ),
        *parts,
        draw.cost("O(1)", "There are always 12 notes, and a scale can't have more steps than that.", "O(1)", "At most 13 notes are returned."),
        draw.remember(
            "**Turning a list: `items[i:] + items[:i]`.**",
            "**A list can hold rules:** the position of a letter gives the size of its step.",
        ),
    ]
