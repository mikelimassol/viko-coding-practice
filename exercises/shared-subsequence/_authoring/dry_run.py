def dry_run(first, second, minutes):
    lines = [trace(lambda: shared_subsequence(first[:count], second, minutes), "return best[-1]", see=lambda now: list(now.best))[1][0] for count in range(len(first) + 1)]
    row, column, path, shared = len(first), len(second), [], []
    while row and column:
        path.append((row, column))
        if first[row - 1] == second[column - 1]:
            shared.append(first[row - 1])
            row, column = row - 1, column - 1
        elif lines[row - 1][column] >= lines[row][column - 1]:
            row -= 1
        else:
            column -= 1
    shared.reverse()
    answer = shared_subsequence(first, second, minutes)
    grid = [[draw.cell(""), draw.cell("–"), *draw.cells(second, "plain")]]
    for number, line in enumerate(lines):
        name = first[number - 1] if number else "–"
        grid.append([draw.cell(name), *[draw.cell(value, "green" if (number, i) in path and first[number - 1] == second[i - 1] else "blue" if (number, i) in path else "grey") for i, value in enumerate(line)]])
    rows = []
    for number, song in enumerate(first, start=1):
        for position, other in enumerate(second, start=1):
            if song == other:
                rows.append([f"{song}, {other}", f"same: {lines[number - 1][position - 1]} + {minutes[song]}", lines[number][position]])
            else:
                rows.append([f"{song}, {other}", f"different: max({lines[number - 1][position]}, {lines[number][position - 1]})", lines[number][position]])
    return answer, [
        draw.idea(
            "Which songs are in both lists in the same order? Songs may be left out. We want the most minutes, not the most songs.",
            "Compare the lists from the front, and look at the **last song of each beginning**. If the two are the same, take the song and add its minutes to the best result without both. If not, one of them has to go: leave out the one or the other, and take the better result. This is **dynamic programming** with a table.",
        ),
        draw.section(
            "1. Fill in the table",
            draw.table(["Songs", "How", "Minutes"], rows),
            draw.grid("best: the most minutes for each pair of beginnings", grid),
            draw.legend(green="A shared song", blue="The way back"),
            draw.text("*Same* uses the box up and to the left. *Different* uses the one above and the one on the left. The code keeps only the line before and the current one."),
            code=draw.block("for song in first:"),
        ),
        draw.section(
            "2. The answer",
            draw.row("The shared songs", draw.cells(shared, "green"), result=f"= {answer}"),
            draw.text("The code gives only the minutes. Going back through the table, from the last box, shows which songs they are."),
            draw.code(f"return {answer}"),
            code="return best[-1]",
        ),
        draw.cost("O(a × b)", "`a` and `b` are the lengths of the two lists. Every pair of songs is compared once.", "O(b)", "Two lines of the table."),
        draw.remember(
            "**Two sequences, same order, gaps allowed → the table of beginnings** (longest common subsequence).",
            "**Same: from the corner. Different: the better one of above and left.**",
            "**Add the minutes instead of 1,** and the most minutes win.",
        ),
    ]
