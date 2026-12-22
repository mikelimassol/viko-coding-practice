def dry_run(length, buildings):
    answer, notes = trace(lambda: demolition_order(length, buildings), "return cost[0][-1]", see=lambda now: (list(now.places), list(now.days), [list(line) for line in now.cost]))
    places, days, cost = notes[0]
    size = len(places)
    figures = []
    for distance in range(2, size):
        rows = []
        for left in range(size - distance):
            right = left + distance
            closed = places[right] - places[left]
            for last in range(left + 1, right):
                total = cost[left][last] + cost[last][right] + days[last] * closed
                rows.append([f"{places[left]} to {places[right]}", f"the one at {places[last]}", f"{cost[left][last]} + {cost[last][right]} + {days[last]} × {closed}", str(total) + (" best" if total == cost[left][right] else "")])
        between = distance - 1
        figures.append(draw.table([f"{between} building{'s' if between > 1 else ''} between", "Last one", "Left + right + last", "Cost"], rows))

    def order(left, right):
        if right - left < 2:
            return []
        closed = places[right] - places[left]
        last = next(last for last in range(left + 1, right) if cost[left][last] + cost[last][right] + days[last] * closed == cost[left][right])
        return [*order(left, last), *order(last, right), (last, closed)]

    steps, standing = [], list(range(size))
    for building, closed in order(0, size - 1):
        steps.append([f"at {places[building]}", f"{days[building]} × {closed}", days[building] * closed])
    return answer, [
        draw.idea(
            "While a building is torn down, the street is closed between its two neighbours that are still standing. So the order matters. Which one should be first? That is hard to say, because it changes the neighbours of the others.",
            "The trick is to ask which one is the **last**. When it is torn down, only the two ends are left, so its cost is known at once. And it stands between the buildings on its left and those on its right the whole time. So the two sides have **nothing to do with each other**, and each is a smaller problem of the same kind.",
            "Solve the small stretches first, then the larger ones. This is **dynamic programming** over stretches.",
        ),
        draw.section(
            "1. The street",
            draw.row("places", draw.cells(places, "blue", {i: f"{days[i]} day{'s' if days[i] != 1 else ''}" if 0 < i < size - 1 else "end" for i in range(size)}, grey=[0, size - 1])),
            draw.text("The two ends count as buildings that always stand."),
            code="places = [0, *(position for position, _ in buildings), length]\ndays = [0, *(needed for _, needed in buildings), 0]",
        ),
        draw.section(
            "2. From short stretches to the whole street",
            *figures,
            draw.text("The cost of a building is its days times the length that is closed. An empty stretch costs 0."),
            code=draw.block("for distance in range(2, len(places)):"),
        ),
        draw.section(
            "3. The answer",
            draw.table(["One best order", "Days × closed", "Cost"], steps),
            draw.text(f"Together {answer}. The code gives only the cost. The order is shown to check it."),
            draw.code(f"return {answer}"),
            code="return cost[0][-1]",
        ),
        draw.cost("O(n³)", "`n` is the number of buildings. There are about n² / 2 stretches, and in each one up to `n` buildings can be the last.", "O(n²)", "One cost for each stretch."),
        draw.remember(
            "**If the first choice changes everything, look at the last one.**",
            "**Dynamic programming over stretches:** short ones first, then longer ones.",
            "**Add a border at both ends,** and no special cases are needed.",
        ),
    ]
