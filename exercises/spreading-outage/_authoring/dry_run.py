def dry_run(grid):
    figures = []
    minute = {(row, column): 0 for row, line in enumerate(grid) for column, square in enumerate(line) if square == "x"}

    def picture(label, now):
        return draw.grid(
            label,
            [
                [
                    draw.cell("·", "grey")
                    if square not in "ox"
                    else draw.cell(minute[row, column], "amber" if minute[row, column] == now else "red")
                    if (row, column) in minute
                    else draw.cell("o", "green")
                    for column, square in enumerate(line)
                ]
                for row, line in enumerate(grid)
            ],
        )

    figures.append(picture("Minute 0: the stations that have failed already", 0))

    def see(now):
        if now.failing:
            minute.update(dict.fromkeys(now.failing, now.minutes + 1))
            figures.append(picture(f"Minute {now.minutes + 1}: {len(now.failing)} more", now.minutes + 1))

    answer, _ = trace(lambda: spreading_outage(grid), "if not failing:", see=see)
    left = answer[1]
    return answer, [
        draw.idea(
            "In each minute, the outage jumps from every failed station to its neighbours: up, down, left and right. So go **minute by minute**, and note who fails next.",
            "Start with **all** the failed stations at once. This is a breadth-first search with several starting points: the wave comes from all sides at the same time, and each station is reached by the nearest one.",
        ),
        draw.section(
            "1. Minute by minute",
            *figures,
            draw.legend(amber="Failed in this minute", red="Failed before", green="Working", grey="No station"),
            draw.text("The number is the minute in which the station failed. Only those from the last minute can reach new ones, because the neighbours of the older ones have failed already."),
            code=draw.block("while True:"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"In the next minute, nobody fails, so it is over after {answer[0]} minute{'s' if answer[0] != 1 else ''}. " + (f"{left} station{'s are' if left > 1 else ' is'} still working, because no failed one is next to {'them' if left > 1 else 'it'}." if left else "No station is working any more.")),
            draw.code(f"return {answer}"),
        ),
        draw.cost("O(n)", "`n` is the number of squares. Each station fails at most once, and then its four neighbours are looked at.", "O(n)", "The set of working stations, and the list of those that failed last."),
        draw.remember(
            "**Something spreads from several places → start the search with all of them.**",
            "**One round is one minute.** Keep the new ones in a list of their own.",
            "**Take a station out of the set when it fails,** and nobody counts it twice.",
        ),
    ]
