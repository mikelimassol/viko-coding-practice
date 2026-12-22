def dry_run(city):
    rows, columns = len(city), len(city[0])
    below = [1] + [0] * (columns - 1)
    counts = {}
    for row in reversed(range(rows)):
        counts[row] = trace(lambda: grid_routes(city[row:]), "return routes[-1]", see=lambda now: list(now.routes))[1][0]
    figures = []
    for row in reversed(range(rows)):
        grid = []
        for line in range(rows):
            grid.append([draw.cell("#", "red") if square == "#" else draw.cell(counts[line][column] if line >= row else "·", "green" if line == row else "blue" if line > row else "grey") for column, square in enumerate(city[line])])
        under = counts.get(row + 1, below)
        sums = []
        for column, square in enumerate(city[row]):
            if square == "#":
                sums.append("blocked: 0")
            elif column == 0:
                sums.append(f"only from below: {under[0]}")
            else:
                sums.append(f"{under[column]} + {counts[row][column - 1]} = {counts[row][column]}")
        figures.append(draw.grid(f"Row {row}: " + ", ".join(sums), grid))
    answer = grid_routes(city)
    return answer, [
        draw.idea(
            "We start at the bottom left and want to get to the top right, going only up and to the right. How many ways are there? Walking all of them would take far too long.",
            "Think about the **last step**. To a square, we can only come from the one **below** or from the one on its **left**. So the number of ways to it is the sum of those two. Fill in the squares row by row, from the bottom. This is **dynamic programming**.",
        ),
        draw.section(
            "1. Row by row, from the bottom",
            *figures,
            draw.legend(green="This row", blue="The rows below", red="Blocked", grey="Not yet"),
            draw.text("The sums are *from below + from the left*. The code keeps only one row: before a value is changed, `routes[column]` still holds the one from the row below."),
            code=draw.block("for line in reversed(city):"),
        ),
        draw.section("2. The answer", draw.text("The last value is the one for the top right corner." + ("" if answer else " It is 0, so there is no way at all.")), draw.code(f"return {answer}"), code="return routes[-1]"),
        draw.cost("O(r × c)", "`r` is the number of rows and `c` the number of columns. Each square is looked at once.", "O(c)", "One row is enough, because a square only needs the row below it."),
        draw.remember(
            "**Ways through a grid → add up where you can come from.**",
            "**A blocked square has 0 ways.** Nothing else has to change.",
            "**One row instead of the whole table:** a common trick to save memory.",
        ),
    ]
