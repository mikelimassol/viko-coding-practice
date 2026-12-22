def dry_run(heights, reach):
    answer, notes = trace(lambda: longest_climb(heights, reach), "return max(max(line) for line in longest)", see=lambda now: ([list(line) for line in now.longest], list(now.squares)) if now.function == "longest_climb" else None)
    longest, squares = notes[0]
    rows, columns = len(heights), len(heights[0])

    def lower(row, column):
        for r, c in ((row - 1, column), (row + 1, column), (row, column - 1), (row, column + 1)):
            if 0 <= r < rows and 0 <= c < columns and heights[row][column] - reach <= heights[r][c] < heights[row][column]:
                yield r, c

    table = []
    for height, row, column in squares:
        come = list(lower(row, column))
        table.append([height, ", ".join(f"{heights[r][c]} (tour of {longest[r][c]})" for r, c in come) or "nowhere", longest[row][column]])
    at = next((row, column) for _, row, column in squares if longest[row][column] == answer)
    way = [at]
    while longest[way[-1][0]][way[-1][1]] > 1:
        row, column = way[-1]
        way.append(next((r, c) for r, c in lower(row, column) if longest[r][c] == longest[row][column] - 1))
    way.reverse()
    return answer, [
        draw.idea(
            f"A tour goes from square to square, always up, but at most {reach} at once. How long can it be? Trying every tour from every square would repeat a lot of work.",
            "For each square, ask: how long is the longest tour that **ends here**? It comes from a lower neighbour, so it is 1 longer than the best tour that ends there. For that, all the lower squares must be known first. So go through the squares **from low to high**.",
        ),
        draw.section(
            "1. From low to high",
            draw.table(["Height", "Can come from", "Longest tour that ends here"], table),
            draw.text("A square that can't be reached from anywhere is a tour of 1 by itself."),
            code="squares.sort()\n...\n" + draw.block("for height, row, column in squares:"),
        ),
        draw.section(
            "2. The answer",
            draw.grid("The heights, with one longest tour", [[draw.cell(heights[row][column], "green" if (row, column) in way else "grey") for column in range(columns)] for row in range(rows)]),
            draw.row("The tour", draw.cells([heights[row][column] for row, column in way], "green"), joiner="→"),
            draw.code(f"return {answer}"),
            code="return max(max(line) for line in longest)",
        ),
        draw.cost("O(n log n)", "`n` is the number of squares. Sorting them takes the most time. After that, each square looks at its four neighbours.", "O(n)", "The sorted list, and one length for each square."),
        draw.remember(
            "**Only going up → no circles.** Then there is an order in which everything is known in time.",
            "**Sort first, then work through.** Recursion with stored results (memoization) works as well.",
            "**The longest tour can end anywhere,** so look at all the squares at the end.",
        ),
    ]
