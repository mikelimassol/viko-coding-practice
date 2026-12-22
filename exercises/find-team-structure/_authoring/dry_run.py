def dry_run(company, team):
    order = []

    def see(now):
        if now.line == "counts.clear()":
            order.append(None)
        else:
            order.append((now.node, now.structure, now.number))

    answer, _ = trace(lambda: find_team_structure(company, team), "counts[number] += 1", "counts.clear()", see=see)
    cut = order.index(None)
    teams, rest = order[:cut], order[cut + 1 :]
    wanted = teams[-1][2]
    numbers = {id(node): number for node, _, number in teams + rest}

    def box(node):
        return draw.cell(node.val, "green" if numbers[id(node)] == wanted else "grey", note=f"no. {numbers[id(node)]}")

    def rows(steps):
        seen, lines = set(), []
        for node, structure, number in steps:
            lines.append([node.val, str(structure), number])
        return lines

    return answer, [
        draw.idea(
            "Comparing the team with every part of the company again and again is slow. Instead, give each part of the chart a **number**, so that equal parts get the same number. Then comparing two whole teams is comparing two numbers.",
            "A part is described by three things: the value at its top, the number of its left side, and the number of its right side. A missing side is 0. If we have seen these three before, use the same number. If not, take a new one.",
        ),
        draw.section(
            "1. Number the team",
            draw_tree("The team", team, box),
            draw.table(["Position", "(value, left, right)", "Number"], rows(teams)),
            draw.text(f"The whole team has number {wanted}. That is what we look for."),
            code=draw.block("def number_of(node):"),
        ),
        draw.section(
            "2. Number the company and count",
            draw_tree("The company", company, box),
            draw.legend(green=f"Number {wanted}: the same as the team", grey="Something else"),
            draw.table(["Position", "(value, left, right)", "Number"], rows(rest)),
            draw.text("The rows go from the bottom up, because a position needs the numbers of both its sides first."),
            code="counts.clear()\nnumber_of(company)\nreturn counts[wanted]",
        ),
        draw.section("3. The answer", draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of positions in both charts. Each gets its number in one step, because the dictionary finds the three values at once.", "O(n)", "The dictionary can have one entry for each position."),
        draw.remember(
            "**Give equal things equal numbers,** and comparing becomes quick.",
            "**A tuple can be a key** of a dictionary, a list can't.",
            "**`setdefault(key, new)`** gives the old value if there is one, and stores the new one if not.",
        ),
    ]
