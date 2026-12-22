def dry_run(tickets, start):
    cities = sorted({city for ticket in tickets for city in ticket} | {start})
    answer, notes = trace(
        lambda: use_every_ticket(tickets, start),
        "waiting.append(unused[city].pop())",
        "trip.append(waiting.pop())",
        see=lambda now: (now.line, now.city, list(now.waiting), list(now.trip), list(now.unused[now.city])),
    )
    rows = []
    for line, city, waiting, trip, unused in notes:
        if line == "trip.append(waiting.pop())":
            rows.append([city, "no ticket left: move it to the trip", " → ".join(waiting[:-1]) or "–", ", ".join([*trip, city])])
        else:
            rows.append([city, f"fly to {unused[-1]}", " → ".join([*waiting, unused[-1]]), ", ".join(trip) or "–"])
    trip = [*notes[-1][3], notes[-1][1]][::-1]
    lines = {}
    for a, b in tickets:
        lines[a, b] = lines.get((a, b), 0) + 1
    table = [[city, ", ".join(sorted(b for a, b in tickets if a == city)) or "–"] for city in cities]
    good = answer is not None
    jumps = [f"{a} → {b}" for a, b in pairwise(trip) if (a, b) not in lines]
    return answer, [
        draw.idea(
            "Use every ticket exactly once, in one trip. Simply flying on can end in a city with no ticket left, while others are still unused. Trying all the orders would take far too long.",
            "The trick: when there is **no way on** from a city, it must be the **end** of the trip. So write it down and go one city back. If that city has unused tickets, make a detour there first. The trip comes out backwards, so turn it around at the end. This is **Hierholzer's method** for a way that uses every line once.",
        ),
        draw.section(
            "1. The tickets of each city",
            draw_graph("The tickets", {city: draw.cell(city, "blue" if city == start else "plain") for city in cities}, [draw_edge(a, b, label=f"{count} times" if count > 1 else "", arrow=True) for (a, b), count in lines.items()]),
            draw.table(["From", "To"], table),
            draw.text("The code keeps each list in reverse, so that `pop()` takes the first city in the alphabet from the end. That is quick."),
            code=draw.block("for origin, destination in sorted(tickets, reverse=True):"),
        ),
        draw.section(
            "2. Fly on, and go back at the end",
            draw.table(["City", "What happens", "waiting", "trip (backwards)"], rows),
            code=draw.block("while waiting:"),
        ),
        draw.section(
            "3. Turn it around and check it",
            draw.row("The trip", draw.cells(trip, "green" if good else "red"), joiner="→"),
            draw.text("Every journey has its ticket, and every ticket is used." if good else f"There is no ticket for {', '.join(jumps)}. So no trip can use all the tickets."),
            draw.code(f"return {answer}"),
            code=draw.block("trip.reverse()", "return trip"),
        ),
        draw.cost("O(n log n)", "`n` is the number of tickets. Sorting takes the most time. After that, each ticket is used once.", "O(n)", "The lists of unused tickets, the cities that are waiting, and the trip."),
        draw.remember(
            "**Use every line once → Hierholzer's method.** Every point once is a different, much harder problem.",
            "**A dead end belongs at the end.** Write the cities down on the way back.",
            "**Check the result.** Not every set of tickets makes one trip.",
        ),
    ]
