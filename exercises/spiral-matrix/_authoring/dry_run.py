def dry_run(size):
    answer = spiral_matrix(size)
    own = 6
    result, notes = trace(lambda: spiral_matrix(own), "matrix[idx][jdx] = element", see=lambda now: (now.edx, now.idx, now.jdx, now.element))
    names, tones = ["right", "down", "left", "up"], ["blue", "green", "amber", "red"]
    side = {(row, column): edx for edx, row, column, _ in notes}
    sizes = [[edx + 1, names[edx % 4], sum(1 for other, *_ in notes if other == edx)] for edx in range(2 * own - 1)]

    def picture(label, until):
        return draw.grid(label, [[draw.cell(result[row][column] if side[row, column] <= until else "·", tones[side[row, column] % 4] if side[row, column] <= until else "grey") for column in range(own)] for row in range(own)])

    this = "The size is 0, so there is nothing to fill." if size == 0 else "There is only one square, and it gets the 1."
    return answer, [
        draw.idea(
            "Walk like a snail: right, down, left, up, and again from the front, always further in. How do we know when to turn? We could test whether the next square is free. But the **lengths of the sides** follow a simple pattern.",
            f"With size {own}, they are {', '.join(str(count) for *_, count in sizes)}. The first is the full size, and then each length comes twice, always 1 less. So the code knows how far to go and never has to look.",
        ),
        draw.section("1. This sample", draw.text(this), draw.code(f"return {answer}"), code="matrix = [[0]*size for row in range(size)]"),
        draw.section(
            f"2. A larger example of our own: size {own}",
            draw.table(["Side", "Direction", "Length"], sizes),
            picture("After the first side", 0),
            picture("After 4 sides, once around", 3),
            picture("Finished", 2 * own),
            draw.legend(blue="Right", green="Down", amber="Left", red="Up"),
            draw.text("`digital` says how the row changes, and `disco` how the column does. `edx % 4` goes through the four directions in a circle."),
            draw.text("The column starts at -1, just outside, because each step moves first and writes then."),
            code=draw.block("digital = [0, 1, 0, -1]", "element += 1"),
        ),
        draw.cost("O(n²)", "`n` is the size. Each of the n × n squares is written once.", "O(n²)", "The matrix itself."),
        draw.remember(
            "**Directions as a list, and `% 4` for the next one.**",
            "**Look for a pattern in the lengths.** It is simpler than testing the borders.",
            "**`[[0] * n] * n` is a trap:** all the rows would be the same list. Use a loop, as here.",
        ),
    ]
