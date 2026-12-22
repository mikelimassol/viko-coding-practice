def dry_run(grid, height, width):
    answer, steps = trace(lambda: shift_grid_check(grid, height, width), "if (name, place) in seen:")
    clashes = [note for note in steps if (note.name, note.place) in note.seen]
    tones = ["blue", "amber", "plain", "grey"]
    zones = [[draw.cell(name or "·", tones[(ward // height * 2 + hour // width) % 4]) for hour, name in enumerate(names)] for ward, names in enumerate(grid)]
    figures = []
    done = set()
    for note in clashes:
        kind, which = note.place
        if (note.name, note.place) in done:
            continue
        done.add((note.name, note.place))

        def inside(ward, hour):
            return which == {"ward": ward, "hour": hour, "zone": (ward // height, hour // width)}[kind]

        rows = [[draw.cell(name or "·", "red" if inside(w, h) and name == note.name else "blue" if inside(w, h) else "grey") for h, name in enumerate(names)] for w, names in enumerate(grid)]
        label = f"zone {which}" if kind == "zone" else f"{kind} {which}"
        figures.append(draw.grid(f"{note.name} is twice in {label}", rows))
    first = grid[0][0]
    return answer, [
        draw.idea(
            "Nobody may appear twice in the same ward (row), hour (column) or zone (block). Checking each row, then each column, then each block means three different loops.",
            "One loop is enough. For every name, note three facts in a **set**: seen in this ward, seen in this hour, seen in this zone. If a fact is there already, that is a clash.",
        ),
        draw.section(
            "1. Which zone is a square in?",
            draw.text(f"`//` divides and rounds down. A zone is {height} wards high and {width} hours wide, so `ward // {height}` and `hour // {width}` stay the same within one zone."),
            draw.grid("Each colour is one zone; a row is a ward, a column is an hour", zones),
            code="zone = (ward // height, hour // width)",
        ),
        draw.section(
            "2. Note three facts for every name",
            draw.table(["Fact", "Value for the first square"], [["ward", f"({first!r}, ('ward', 0))"], ["hour", f"({first!r}, ('hour', 0))"], ["zone", f"({first!r}, ('zone', (0, 0)))"]]) if first else draw.text("Empty squares are skipped."),
            draw.text(f"{len(steps)} facts were checked. " + ("These were in the set already:" if figures else "None of them came up twice, so there is no clash.")),
            *figures,
            *([draw.legend(red="Twice", blue="The same ward, hour or zone")] if figures else []),
            code=draw.block('for place in (("ward", ward), ("hour", hour), ("zone", zone)):'),
        ),
        draw.section("3. The answer", draw.text("`clashes` is a set, so a name is in it only once, and `sorted` puts the names in order."), draw.code(f"return {answer}")),
        draw.cost("O(s)", "`s` is the number of squares. Each gives three facts, and a set finds a fact in about one step. Sorting the few names at the end adds a little.", "O(s)", "The set holds up to three facts for each square."),
        draw.remember(
            "**\"Twice in the same …\" is a job for a set** of (name, place).",
            "**Block number: `row // height, column // width`.**",
            "**Label the facts** with `ward` or `hour`, or ward 1 and hour 1 would be mixed up.",
        ),
    ]
