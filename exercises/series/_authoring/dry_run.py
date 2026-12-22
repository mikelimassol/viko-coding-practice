def dry_run(series, length):
    answer = slices(series, length)
    figures = [
        draw.row(
            f"idx = {idx}: from position {idx} up to, but not including, {idx + length}",
            draw.cells(series, "grey", blue=range(idx, idx + length)),
            result=f"series[{idx}:{idx + length}] = {part!r}",
        )
        for idx, part in enumerate(answer)
    ]
    return answer, [
        draw.idea(
            f"Lay a frame that is {length} wide over the text, write down what is in it, and move it one place to the right. Stop when it reaches the end.",
            "In Python, `series[a:b]` is a **slice**: the characters from position `a` up to, but not including, `b`. Positions count from 0.",
        ),
        draw.section(
            "1. Check the input",
            draw.table(
                ["Check", "Here", "Error?"],
                [
                    ["Is the series empty?", repr(series), "no"],
                    ["Is the length zero or negative?", length, "no"],
                    ["Is the length more than the series?", f"{length} ≤ {len(series)}", "no"],
                ],
            ),
            code=draw.block("if not series:"),
        ),
        draw.section(
            "2. Cut out every slice",
            draw.text(f"The frame fits in {len(series)} - {length} + 1 = {len(answer)} place{'' if len(answer) == 1 else 's'}. `range({len(answer)})` counts them from 0."),
            *figures,
            draw.legend(blue="In the slice", grey="Outside"),
            code="return [series[idx:idx + length] for idx in range(len(series) - length + 1)]",
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost(
            'O(n × length)',
            '`n` is the length of the text. There are about n slices, and each one copies `length` characters.',
            'O(n × length)',
            'The answer holds all these slices.',
        ),
        draw.remember(
            "**Number of slices:** length of the text - length of a slice + 1.",
            "**The end of a slice is not included:** `\"12\"[0:1]` is `\"1\"`.",
            "**Check for errors first**, so the main line stays simple.",
        ),
    ]
