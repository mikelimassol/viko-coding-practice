def dry_run(roof):
    answer, notes = trace(lambda: landing_pad_site(roof), "above = sides", see=lambda now: (now.bottom, list(now.sides[1:]), now.best and list(now.best)))
    known = {bottom: sides for bottom, sides, _ in notes}
    figures = []
    for bottom, sides, best in notes:
        grid = [[draw.cell("#", "grey", note="") if spot == "#" else draw.cell(known[row][column] if row <= bottom else "·", "green" if row == bottom else "blue" if row < bottom else "grey") for column, spot in enumerate(line)] for row, line in enumerate(roof)]
        figures.append(draw.grid(f"Row {bottom}. " + (f"The largest so far: side {best[2]}, top left corner at ({best[0]}, {best[1]})" if best else "No free spot so far"), grid))
    example = None
    for bottom in range(1, len(roof)):
        for right in range(1, len(roof[0])):
            if known[bottom][right] > 1 and example is None:
                example = (bottom, right)
    why = []
    if example:
        bottom, right = example
        three = [known[bottom - 1][right - 1], known[bottom - 1][right], known[bottom][right - 1]]
        why = [draw.text(f"For example, the spot ({bottom}, {right}): the three neighbours have {three[0]}, {three[1]} and {three[2]}. So it gets 1 + min({', '.join(map(str, three))}) = {known[bottom][right]}.")]
    last = []
    if answer:
        top, left, side = answer
        last = [draw.grid("The site", [[draw.cell(spot, "green" if top <= row < top + side and left <= column < left + side else "grey") for column, spot in enumerate(line)] for row, line in enumerate(roof)])]
    return answer, [
        draw.idea(
            "We look for the largest free square. For each spot, ask: how large can a free square be whose **bottom right corner** is here?",
            "A square with side 3 at this corner consists of three squares with side 2, which end **above**, to the **left** and at the spot **between** them, plus this corner. So the smallest of these three decides. The side is 1 more than that. This is **dynamic programming**: each value comes from three that are known.",
        ),
        draw.section(
            "1. Row by row",
            *figures,
            draw.legend(green="This row", blue="Known", grey="Not free, or not yet"),
            *why,
            draw.text("At the edges, a neighbour is missing and counts as 0. A spot that isn't free is 0 as well."),
            code=draw.block("for bottom, line in enumerate(roof):"),
        ),
        draw.section("2. The answer", *last, draw.text("Row and column of the top left corner, and the side." if answer else "There is no free spot, so there is no site."), draw.code(f"return {answer}"), code="return best"),
        draw.cost("O(r × c)", "`r` is the number of rows and `c` the number of columns. Each spot needs one small calculation.", "O(c)", "Only the row above is kept."),
        draw.remember(
            "**Largest square → `1 + min` of the three neighbours.**",
            "**Name a square by one corner,** and count every square only once.",
            "**From the bottom right to the top left corner:** subtract the side and add 1.",
        ),
    ]
