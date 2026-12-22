def dry_run(plain_text):
    answer = cipher_text(plain_text)

    def show(text):
        clean = _cleanse(text)
        size = int(ceil(sqrt(len(clean))))
        lines = _chunks_of(clean, size)
        return clean, size, lines

    own = "Bring 2 maps!"
    clean, size, lines = show(own)
    result = cipher_text(own)
    tones = ["blue", "green", "amber", "plain"]
    padded = [line.ljust(size) for line in lines]
    grid = [[draw.cell(letter if letter != " " else "·", tones[i % 4] if letter != " " else "grey") for i, letter in enumerate(line)] for line in padded]
    this = "The text is empty, so there is nothing to encode." if not plain_text else "There are only dots, dashes and spaces. After cleaning, nothing is left."
    return answer, [
        draw.idea(
            "Write the text into a **square**, line by line, and read it **column by column**. That mixes up the letters.",
            "First, everything but letters and digits goes out, and all letters become small. The width of the square is the square root of the length, **rounded up**, so that everything fits.",
        ),
        draw.section("1. This sample", draw.text(this), draw.code(f"return {answer!r}"), code="plain_text = _cleanse(plain_text)"),
        draw.section(
            f"2. A longer example of our own: {own!r}",
            draw.row("Cleaned", draw.cells(clean, "plain")),
            draw.text(f"There are {len(clean)} letters and digits. The square root is about {sqrt(len(clean)):.1f}, rounded up {size}. So each line has {size}."),
            draw.grid("Written in lines, read in columns", grid),
            draw.text("Each colour is one column, and one word of the result. Where a line is too short, a space fills the gap: `zip_longest` does that. (A dot stands for a space here.)"),
            draw.code(f"return {result!r}"),
            code=draw.block("square_size = int(ceil(sqrt(len(plain_text))))", "square = _chunks_of(plain_text, square_size)") + "\nreturn ' '.join([''.join(column)",
        ),
        draw.cost("O(n × √n)", "`n` is the length of the text. Writing and reading take `n` steps. But cutting off one line at a time copies the rest of the text each time, once for every line, and there are about √n lines.", "O(n × √n)", "Those copies stay in memory while the function calls itself. With slices in a loop, both would be O(n)."),
        draw.remember(
            "**Rows to columns → `zip(*rows)`,** or `zip_longest` when the rows have different lengths.",
            "**Round up with `ceil`,** or the text doesn't fit.",
            "**Clean first, then count.** The size depends on the cleaned text.",
        ),
    ]
