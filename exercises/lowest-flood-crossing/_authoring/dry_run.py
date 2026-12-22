def dry_run(depths):
    rows, columns = len(depths), len(depths[0])

    def picture(label, tone):
        return draw.grid(label, [[draw.cell(depths[row][column], tone((row, column))) for column in range(columns)] for row in range(rows)])

    _, notes = trace(
        lambda: safest_depth(depths),
        "if column == len(depths[0]) - 1:",
        see=lambda now: (now.deepest, (now.row, now.column)),
    )
    first, done = [], []
    for deepest, square in notes:
        done.append(square)
        end = square[1] == columns - 1
        first.append([str(square), depths[square[0]][square[1]], deepest, "right side: finished" if end else "go on"])
    limit = notes[-1][0]
    _, rounds = trace(lambda: shortest_crossing(depths, limit), "following = []", see=lambda now: (now.squares, list(now.current), set(now.seen)))
    steps = []
    for squares, current, seen in rounds:
        end = any(column == columns - 1 for _, column in current)
        steps.append(picture(f"{squares} square{'s' if squares > 1 else ''}" + (": the right side is reached" if end else ""), lambda at: "green" if at in current else "blue" if at in seen else "red" if depths[at[0]][at[1]] > limit else "plain"))
    answer = lowest_flood_crossing(depths)
    return answer, [
        draw.idea(
            "There are two questions. First: how deep must the water be at least, on the best way from left to right? Only the **deepest square** of a way counts. Then: how short can a way be that never gets deeper than that?",
            "For the first one, always go on with the square that can be reached through the **shallowest water**. A **heap** gives it at once. That is Dijkstra's method, with the deepest square in place of the length. For the second one, a **breadth-first search** in rounds finds the shortest way.",
        ),
        draw.section(
            "1. Which depth is needed?",
            picture("Start with the whole left column", lambda at: "blue" if at[1] == 0 else "grey"),
            draw.table(["Square", "Its depth", "Deepest so far", ""], first),
            picture(f"Squares taken from the heap. The answer is {limit}", lambda at: "green" if at == done[-1] else "blue" if at in done else "grey"),
            draw.text("Squares are (row, column). The first square on the right side ends the search. All the others still waiting are at least as deep."),
            code=draw.block("def safest_depth(depths):"),
        ),
        draw.section(
            f"2. The shortest way with depths up to {limit}",
            *steps,
            draw.legend(green="Reached in this round", blue="Reached before", red="Too deep", plain="Not reached"),
            code=draw.block("def shortest_crossing(depths, deepest):"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n log n)", "`n` is the number of squares. Each goes into the heap at most once, and a heap needs about `log n` steps for that. The second search takes only `n` steps.", "O(n)", "The heap and the set of squares we have seen."),
        draw.remember(
            "**The best way, where only its worst place counts → Dijkstra with `max` in place of `+`.**",
            "**Two wishes in order: solve them one after the other.** First the depth, then the length.",
            "**Start with the whole edge at once,** not with each square by itself.",
        ),
    ]
