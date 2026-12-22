def dry_run(strings):
    answer = rectangles(strings)
    own = ["+--+-+", "|  | |", "+--+-+"]
    corners = search_corners(own)
    quartets = list(itertools.combinations(corners, r=4))
    possible = [quartet for quartet in quartets if possible_rect(quartet)]
    good = [quartet for quartet in possible if validate_rect(quartet, own)]

    def picture(label, quartet, tone):
        places = {(corner.idx, corner.jdx) for corner in quartet}
        top, bottom = min(r for r, _ in places), max(r for r, _ in places)
        left, right = min(c for _, c in places), max(c for _, c in places)

        def paint(r, c):
            if (r, c) in places:
                return tone
            edge = top <= r <= bottom and left <= c <= right and (r in (top, bottom) or c in (left, right))
            return "blue" if edge and len(places) == 4 else "grey"

        return draw.grid(label, [[draw.cell(sign if sign != " " else "·", paint(r, c)) for c, sign in enumerate(line)] for r, line in enumerate(own)])

    this = "There are no lines, so there are no rectangles." if not strings else "The only line is empty. There is no corner in it, so there are no rectangles."
    return answer, [
        draw.idea(
            "A rectangle has four corners, and each corner is a `+`. So find all the `+`, and look at **every group of four**. Do they form a rectangle, and are the sides really drawn?",
            "For the first question, there is a neat test: the middle of a rectangle is **equally far from all four corners**, up and down as well as left and right.",
        ),
        draw.section("1. This sample", draw.text(this), draw.code(f"return {answer}"), code="if not strings:\n    return rectangle_total\n...\nif not corners:\n    return rectangle_total"),
        draw.section(
            "2. A larger example of our own: find the corners",
            draw.grid("The drawing", [[draw.cell(sign if sign != " " else "·", "amber" if sign == "+" else "grey") for sign in line] for line in own]),
            draw.text(f"There are {len(corners)} corners. That gives {len(quartets)} groups of four, and {len(possible)} of them have the form of a rectangle."),
            code="quartets = list(itertools.combinations(corners, r=4))\npaths = (quartet for quartet in quartets if possible_rect(quartet))",
        ),
        draw.section(
            "3. Are the sides drawn?",
            *[picture(f"Rectangle {number}", quartet, "green") for number, quartet in enumerate(good, start=1)],
            draw.text("Between two corners in one line, there may only be `-` and `+`. Between two in one column, only `|` and `+`. A `+` in the middle of a side is fine, it is a corner of another rectangle."),
            draw.code(f"return {len(good)}"),
            code=draw.block("def path(corner1, corner2, item):"),
        ),
        draw.cost("O(c⁴)", "`c` is the number of corners. There are about c⁴ / 24 groups of four, and that grows fast: 100 corners have almost 4 million. It is enough to choose **two** corners, top left and bottom right, because the other two follow from them.", "O(c⁴)", "The code puts all the groups into a list. Going through them one by one would save that."),
        draw.remember(
            "**Two opposite corners fix a rectangle.** In an interview, start from that.",
            "**`itertools.combinations(items, 4)`** gives every group of four once.",
            "**Check the cheap condition first,** and walk along the sides only for what is left.",
        ),
    ]
