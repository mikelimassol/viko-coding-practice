def dry_run(input_grid):
    answer = convert(input_grid)
    index = OCR_LIST.index(split_ocr(input_grid)[0])

    def picture(rows, tone):
        return [draw.cells([c if c != " " else "·" for c in row], "grey", **{tone: [i for i, c in enumerate(row) if c != " "]}) for row in rows]

    return answer, [
        draw.idea(
            "Each digit is drawn with lines in a box that is 3 characters wide and 4 rows high. To read a digit, compare its box with the drawings of all ten digits. The position of the one that matches **is** the digit.",
        ),
        draw.section(
            "1. Check the size",
            draw.table(["Check", "Here"], [["Rows: a multiple of 4?", f"{len(input_grid)}, yes"], ["Columns: a multiple of 3?", f"{len(input_grid[0])}, yes"]]),
            code=draw.block("if len(input_grid) != NUM_ROWS:") + "\n...\n" + draw.block("if len(input_grid[0]) % NUM_COLS:"),
        ),
        draw.section(
            "2. Cut the line into boxes",
            draw.text("`NUM_COLS * jam` is the column where box number `jam` starts. Here there is only one box, from column 0 to 2."),
            draw.grid("The box", picture(input_grid, "blue")),
            code=draw.block("def split_ocr(ocr):"),
        ),
        draw.section(
            "3. Find it among the ten digits",
            draw.text("`OCR_LIST` holds the drawings of 0 to 9 in this order. `index` returns the position of the first one that is equal."),
            *(draw.grid(f"The drawing of {n}: " + ("equal!" if n == index else "different"), picture(["".join(row) for row in OCR_LIST[n]], "green" if n == index else "red")) for n in range(index + 1)),
            draw.text("If no drawing matches, `index` raises a `ValueError`, and the digit becomes `?`."),
            draw.code(f"return {answer!r}"),
            code=draw.block("for num in numbers:"),
        ),
        draw.cost("O(n)", "`n` is the number of characters in the grid. Each box is compared with at most ten drawings, and ten is a constant.", "O(n)", "The boxes are copies of parts of the grid."),
        draw.remember(
            "**Let the code cut up its own table:** the ten drawings are written as text and split with the same function as the input.",
            "**Position in the list = the digit.** No long chain of `if` is needed.",
        ),
    ]
