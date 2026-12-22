def dry_run(rows):
    answer = tally(rows)

    def picture(lines):
        table = defaultdict(lambda: [0, 0, 0])
        figures = []
        for line in lines:
            for team, result in parse_game(line):
                table[team][result] += 1
            figures.append(draw.text(f"`{line}`"))
            figures.append(draw.table(["Team", "Wins", "Draws", "Losses"], [[team, *games] for team, games in table.items()]))
        return figures, table

    own = ["Reds;Blues;win", "Greens;Reds;draw", "Blues;Greens;loss"]
    lines = rows or own
    figures, table = picture(lines)
    ranking = sorted(table.items(), key=lambda group: (-calculate_points(group[1]), group[0]))
    more = []
    if rows:
        more_figures, more_table = picture(own)
        more = [draw.text("Three games of our own show how the counts grow:"), *more_figures]
        more_ranking = sorted(more_table.items(), key=lambda group: (-calculate_points(group[1]), group[0]))
    else:
        more_ranking = ranking
    points = [[team, f"{games[0]} × 3 + {games[1]} = {calculate_points(games)}"] for team, games in more_ranking]
    return answer, [
        draw.idea(
            "Count first, print later. For each team, keep three numbers: wins, draws and losses. Points and games played can be worked out from them, so there is no need to store those.",
            "One line of input is about **two** teams. A win for one is a loss for the other, and a draw is a draw for both.",
        ),
        draw.section(
            "1. Count the results",
            *([] if rows else [draw.text("There are no games in this sample, so only the heading is printed. Here are three games of our own:")]),
            *figures,
            *more,
            draw.text("A result is a position in the list: `win` is 0, `draw` is 1 and `loss` is 2. `defaultdict` starts a new team with `[0, 0, 0]`."),
            code=draw.block("for line in data:"),
        ),
        draw.section(
            "2. Sort and print",
            draw.table(["Team, in order (our own games)", "Points"], points),
            draw.text("The key for sorting is a pair: the points with a **minus**, so that the most come first, and then the name, for teams with the same points."),
            code=draw.block("for team, games in sorted("),
        ),
        draw.section("3. The answer", draw.code("\n".join(answer))),
        draw.cost("O(g + t log t)", "`g` is the number of games and `t` the number of teams. Each game is counted once, and then the teams are sorted.", "O(t)", "There are three numbers for each team."),
        draw.remember(
            "**Store the counts, work out the rest.** Then the numbers can't contradict each other.",
            "**Highest first, then by name:** sort by `(-points, name)`.",
            "**`{0:30}`** in a format means *at least 30 characters wide*. That lines up the columns.",
        ),
    ]
