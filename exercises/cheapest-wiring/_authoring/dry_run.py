def dry_run(buildings, existing, offers):
    figures, laid = [], []

    def see(now):
        return now.a, now.b, now.groups, list(now.above)

    answer, notes = trace(lambda: cheapest_wiring(buildings, existing, offers), "if a != b:", see=see)
    order = [(a, b, 0) for a, b in existing] + sorted(offers, key=lambda offer: offer[2])
    total = 0
    colours = ["blue", "green", "amber", "red", "plain"]

    def picture(label, lines, extra=()):
        group = list(range(buildings))
        for a, b, _ in lines:
            old, new = group[a], group[b]
            group = [new if one == old else one for one in group]
        return draw_graph(
            label,
            {number: draw.cell(number, colours[group[number] % 5] if group.count(group[number]) > 1 else "grey") for number in range(buildings)},
            [draw_edge(a, b, label="free" if not cost else str(cost), tone="green") for a, b, cost in lines] + list(extra),
        )

    for (a, b, cost), (one, two, _, _) in zip(order, notes, strict=True):
        price = f"{cost}" if cost else "free"
        if one != two:
            laid.append((a, b, cost))
            total += cost
            figures.append(picture(f"{a}–{b}, {price}: joins two groups, so take it. Total: {total}", laid))
        else:
            figures.append(picture(f"{a}–{b}, {price}: {a} and {b} are connected already, so leave it out", laid, [draw_edge(a, b, label=price, tone="red")]))
    groups = buildings - len(laid)
    return answer, [
        draw.idea(
            "All the buildings have to be connected, as cheaply as possible. The trick: go through the cables **from cheap to expensive**, and take each one that joins two groups which are not connected yet. A cable inside one group would cost money and change nothing.",
            "Why is that right? Two groups have to be joined somehow. The first cable that does it is the cheapest one, so nothing is lost by taking it. This is **Kruskal's method**, and the result is called a **minimum spanning tree**.",
        ),
        draw.section(
            "1. From cheap to expensive",
            draw.row("The order", [draw.cell(f"{a}–{b}", "blue", note=str(cost) if cost else "free") for a, b, cost in order]),
            draw.text("Cables that are there already cost nothing, so they come first." if existing else "There are no cables yet."),
            code="free = [(a, b, 0) for a, b in existing]",
        ),
        draw.section(
            "2. Take what joins two groups",
            *figures,
            draw.text("Buildings of the same colour are in one group, and grey ones are alone. Red lines are not taken."),
            code=draw.block("for a, b, cost in free + sorted(offers, key=lambda offer: offer[2]):"),
        ),
        draw.section(
            "3. Are two buildings in the same group?",
            draw.text("In each group, everybody points to somebody above, and the way up ends at one **top**. Two buildings with the same top are in the same group. This is called **union-find**."),
            code=draw.block("def top(building):"),
        ),
        draw.section(
            "4. The answer",
            draw.text("There is only one group left, so everything is connected." if groups == 1 else f"There are still {groups} groups, and no cable is left to join them. So it is impossible."),
            draw.code(f"return {answer}"),
            code="return total if groups == 1 else None",
        ),
        draw.cost("O(n log n)", "`n` is the number of buildings and cables. Sorting the offers takes the most time. Finding the tops is quick, because the way up gets shorter each time.", "O(n)", "The sorted list, and one entry for each building."),
        draw.remember(
            "**Connect everything at the lowest price → minimum spanning tree.**",
            "**Sort by price, then join groups** with union-find.",
            "**Count the groups.** At 1, all is connected.",
        ),
    ]
