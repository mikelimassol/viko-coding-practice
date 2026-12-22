def dry_run(heights):
    rows, columns = len(heights), len(heights[0])
    river_edge, canal_edge = [(row, 0) for row in range(rows)], [(row, columns - 1) for row in range(rows)]

    def climbs(edge):
        steps = []
        reached, _ = trace(lambda: climb(heights, edge), "reached.add(square)", see=lambda now: steps.append(((now.row, now.column), now.square)))
        return reached, steps

    def picture(label, tone):
        return draw.grid(label, [[draw.cell(heights[row][column], tone((row, column))) for column in range(columns)] for row in range(rows)])

    def table(steps):
        return draw.table(["From", "Up to", "Heights"], [[str(one), str(two), f"{heights[two[0]][two[1]]} ≥ {heights[one[0]][one[1]]}"] for one, two in steps])

    answer = two_basin_runoff(heights)
    river, up_river = climbs(river_edge)
    canal, up_canal = climbs(canal_edge)
    return answer, [
        draw.idea(
            "Where does the water from each square go? Following it down from every square would repeat a lot of work.",
            "Turn it around: start **at the river** and climb. From a square that drains into the river, go to every neighbour that is at least as high, because its water can flow down to us. All the squares we reach this way drain into the river. Then do the same from the canal.",
        ),
        draw.section(
            "1. Climb from the river, on the left",
            picture("Start with the left column", lambda at: "blue" if at in river_edge else "grey"),
            *([table(up_river)] if up_river else [draw.text("No neighbour is high enough.")]),
            picture("All of these drain into the river", lambda at: "blue" if at in river else "grey"),
            draw.text("Squares are (row, column). The neighbours are above, below, left and right."),
            code=draw.block("def climb(heights, edge):"),
        ),
        draw.section(
            "2. Climb from the canal, on the right",
            *([table(up_canal)] if up_canal else [draw.text("No neighbour is high enough.")]),
            picture("All of these drain into the canal", lambda at: "amber" if at in canal else "grey"),
            code="canal = climb(heights, [(row, columns - 1) for row in range(rows)])",
        ),
        draw.section(
            "3. Put both together",
            picture("Who drains where?", lambda at: "green" if at in river and at in canal else "blue" if at in river else "amber" if at in canal else "grey"),
            draw.legend(blue="Only the river", amber="Only the canal", green="Both", grey="Neither"),
            draw.text("`&` gives what is in both sets, `|` what is in at least one of them."),
            draw.code(f"return {answer}"),
            code=draw.block("both = len(river & canal)", "return [len(river) - both, len(canal) - both, both, neither]"),
        ),
        draw.cost("O(n)", "`n` is the number of squares. Each climb visits a square at most once and looks at its four neighbours.", "O(n)", "The two sets of squares that were reached."),
        draw.remember(
            "**Many starts, one goal → search backwards from the goal.**",
            "**Going backwards turns the comparison around:** up instead of down.",
            "**Sets** make *both*, *only one* and *neither* easy to count.",
        ),
    ]
