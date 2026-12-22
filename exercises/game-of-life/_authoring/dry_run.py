def dry_run(matrix):
    def show(cells):
        result, notes = trace(lambda: tick(cells), "current = matrix[r][c]", see=lambda now: (now.r, now.c, now.neighbors))
        counts = {(r, c): count for r, c, count in notes}
        names = {1: "■", 0: "·"}
        now = [[draw.cell(names[cell], "green" if cell else "grey") for cell in line] for line in cells]
        around = [[draw.cell(counts[r, c], "green" if cell and result[r][c] else "red" if cell else "blue" if result[r][c] else "grey") for c, cell in enumerate(line)] for r, line in enumerate(cells)]
        after = [[draw.cell(names[cell], "green" if cell else "grey") for cell in line] for line in result]
        return result, [draw.grid("Now", now), draw.grid("How many living neighbours?", around), draw.grid("One step later", after)]

    answer = tick(matrix)
    own = [[0, 1, 0], [0, 1, 0], [0, 1, 0]]
    legend = draw.legend(green="Lives on", red="Dies", blue="Comes to life", grey="Stays dead")
    result, figures = show(own)
    if matrix:
        _, first = show(matrix)
        this = [*first, draw.text("The only living cell has no neighbours, so it dies.")]
    else:
        this = [draw.text("There are no cells, so the answer is an empty list.")]
    return answer, [
        draw.idea(
            "Each cell looks at its **eight neighbours** and counts the living ones. A living cell lives on with 2 or 3 of them. A dead cell comes to life with exactly 3. All the others are dead in the next step.",
            "All the cells change **at the same time**. So the new state goes into a new grid. If we changed the old one, the next cells would count wrong neighbours.",
        ),
        draw.section("1. This sample", *this, draw.code(f"return {answer}"), code=draw.block("if not matrix:", "cols = len(matrix[0])")),
        draw.section(
            "2. A line of three cells, our own example",
            *figures,
            legend,
            draw.text("The colours belong to the grid in the middle. The line turns from upright to flat, and in the next step it turns back."),
            code=draw.block("def count_neighbors(r, c):") + "\n...\n" + draw.block("for r in range(rows):"),
        ),
        draw.cost("O(n)", "`n` is the number of cells. For each one, eight neighbours are looked at, and that number never changes.", "O(n)", "The new grid."),
        draw.remember(
            "**Everything changes at once → write into a new grid.**",
            "**Write the eight directions as a list,** and one loop is enough.",
            "**Check the borders before you look:** `0 <= nr < rows`.",
        ),
    ]
