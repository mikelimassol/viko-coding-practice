def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    word = script[-1]["run"].split("'")[1]

    def picture(label, search, tones):
        return draw.grid(label, [[draw.cell(letter, tones.get((x, y), "grey")) for x, letter in enumerate(line)] for y, line in enumerate(search.rows)])

    def places(found):
        start, end = found
        length = max(abs(end.x - start.x), abs(end.y - start.y))
        dx, dy = (end.x - start.x) // max(length, 1), (end.y - start.y) // max(length, 1)
        return [(start.x + dx * i, start.y + dy * i) for i in range(length + 1)]

    puzzle = step.names["puzzle"]
    found = puzzle.search(word)
    starts = [(x, y) for y, line in enumerate(puzzle.rows) for x, letter in enumerate(line) if letter == word[0]]
    if found:
        this = [picture(f"The first letter, {word[0]}, is at (0, 0). Going to the right, every letter fits", puzzle, dict.fromkeys(places(found), "green"))]
        words = draw.code(f"return {found}")
    else:
        this = [picture(f"There is no {word[0]} in the grid, so {word} can't start anywhere", puzzle, dict.fromkeys(starts, "amber"))]
        words = draw.code("return None")
    own, wanted = WordSearch(["sund", "taow", "ogks", "dcat"]), "dog"
    result, tries = trace(
        lambda: own.search(wanted),
        "return None",
        "return position, current - direction",
        see=lambda now: (now.position.x, now.position.y, now.direction.x, now.direction.y, now.current.x, now.current.y, now.letter) if now.function == "find" else None,
    )
    names = {(1, 0): "right", (-1, 0): "left", (0, 1): "down", (0, -1): "up", (1, 1): "down right", (1, -1): "up right", (-1, 1): "down left", (-1, -1): "up left"}
    rows = []
    for x, y, dx, dy, cx, cy, letter in filter(None, tries):
        if own.rows[y][x] != wanted[0]:
            continue
        inside = 0 <= cx < own.width and 0 <= cy < own.height
        fits = (x, y) == (result[0].x, result[0].y) and (dx, dy) == (-1, 1)
        rows.append([f"({x}, {y})", names[dx, dy], f"{wanted}: found" if fits else f"needs {letter}, but there is {own.rows[cy][cx]}" if inside else f"needs {letter}, but the grid ends"])
    return answer, [
        draw.idea(
            "A word lies in a straight line, in one of **eight directions**. So take every place as a possible start, and every direction from there, and compare letter by letter. At the first wrong letter, give up and try the next direction.",
            "A direction is a small step, such as (1, 0) for one to the right or (-1, 1) for down left. Adding it again and again walks along the line.",
        ),
        draw.section("1. This sample", *this, words, code=draw.block("def search(self, word):")),
        draw.section(
            f"2. A larger example of our own: find {wanted!r}",
            picture("The first letter is here", own, {(x, y): "amber" for y, line in enumerate(own.rows) for x, letter in enumerate(line) if letter == wanted[0]}),
            draw.table(["Start", "Direction", "Result"], rows),
            picture("Found", own, dict.fromkeys(places(result), "green")),
            draw.text("Places are (column, row), counted from the top left. All the other starts fail at the first letter, so they are left out here."),
            draw.code(f"return {result}"),
            code=draw.block("def find(self, word, position, direction):"),
        ),
        draw.cost("O(n × L)", "`n` is the number of letters in the grid and `L` the length of the word. From each place, there are 8 directions with at most `L` letters each. The 8 never changes, so it is left out.", "O(1)", "Only a few positions are remembered."),
        draw.remember(
            "**Eight directions → a list of small steps,** and one loop for all of them.",
            "**Check the borders first.** In Python, `rows[-1]` is no error but the last row.",
            "**The word is straight here.** If it could bend, you would need backtracking.",
        ),
    ]
