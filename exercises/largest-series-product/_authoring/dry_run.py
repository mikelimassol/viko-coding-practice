def dry_run(series, size):
    answer = largest_product(series, size)
    windows = slices(series, size)
    best, figures = None, []
    for start, window in enumerate(windows):
        product = reduce(mul, window)
        news = best is None or product > best
        best = product if news else best
        figures.append(
            draw.row(
                f"Start at position {start}",
                draw.cells(series, "grey", **{"green" if news else "blue": range(start, start + size)}),
                result=f"{' × '.join(map(str, window))} = {product}" + (", the largest so far" if news else f", the largest stays {best}"),
            )
        )
    return answer, [
        draw.idea(
            f"Look at every group of {size} neighbouring digits, multiply each group, and keep the largest product. A group that slides along like this is called a **window**.",
            f"With {len(series)} digits, a window of {size} fits in {len(windows)} place{'s' if len(windows) > 1 else ''}: {len(series)} - {size} + 1 = {len(windows)}. The `+ 1` is easy to forget.",
        ),
        draw.section(
            "1. Turn the text into numbers",
            draw.text("`series` is text, and text can't be multiplied like numbers. `int` turns each character into a digit."),
            draw.row("numbers", draw.cells(series, "blue")),
            code="numbers = [int(digit) for digit in series]",
        ),
        draw.section(
            "2. Multiply every window",
            draw.text("`reduce(mul, slice)` multiplies the numbers of a window one after another. `max` then keeps the largest result."),
            *figures,
            draw.legend(green="Largest so far", blue="This window", grey="Outside the window"),
            code="return max(reduce(mul, slice) for slice in slices(series, size))",
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost(
            'O(n × size)',
            '`n` is the number of digits. There are about n windows, and for each one we multiply `size` digits.',
            'O(n × size)',
            '`slices` builds all the windows as lists before they are multiplied. Working on one window at a time would save that memory.',
        ),
        draw.remember(
            "**Number of windows:** length - size + 1.",
            "**Check the input first:** a window longer than the text, or something that isn't a digit, is an error.",
            "**A zero** makes the product of every window it is in zero.",
        ),
    ]
