def dry_run(start, target, allowed):
    answer, notes = trace(
        lambda: rename_steps(start, target, allowed),
        "names = reached",
        see=lambda now: sorted(now.reached),
    )
    rounds = [[start], *notes, [target]]

    def near(one, two):
        return two in swaps(one) or bool(set(gaps(one)) & set(gaps(two)))

    def how(one, two):
        return "swap" if two in swaps(one) else "1 letter"

    boxes, places, edges, came = {start: 0}, {}, [], {}
    widest = max(map(len, rounds))
    for number, group in enumerate(rounds):
        for column, name in enumerate(group):
            places[name] = (round((widest - len(group)) / 2 + column, 2) * 1.6, number * 1.2)
            if number:
                parent = next(other for other in rounds[number - 1] if near(other, name))
                came[name] = parent
                edges.append((parent, name))
    way = [target]
    while way[-1] != start:
        way.append(came[way[-1]])
    way.reverse()

    def picture(label, until, final=False):
        shown = [name for group in rounds[: until + 1] for name in group]
        return draw_graph(
            label,
            {name: draw.cell(name, "green" if (final and name in way) or name == target else "amber" if name in rounds[until] else "blue") for name in shown},
            [draw_edge(one, two, label=how(one, two), tone="green" if final and two in way else "plain") for one, two in edges if two in shown],
            places,
        )

    figures = []
    for number in range(1, len(rounds)):
        found = rounds[number]
        figures.append(picture(f"Step {number}: " + (f"{target} is reached, so stop" if target in found else f"new names: {', '.join(found)}"), number, target in found))
    example = gaps(start)
    return answer, [
        draw.idea(
            "Each name is a point, and two names are joined if one step leads from one to the other: changing one letter, or swapping two letters that are next to each other. We look for the **shortest way**.",
            "So search in rounds: first all the names that can be reached with 1 step, then with 2, and so on. This is **breadth-first search**. The first time the target comes up, we have the smallest number of steps.",
            "To find the neighbours quickly, don't compare all the names. Two names that differ in one letter have the same **name with a gap**: `cat` and `cot` both have `c_t`.",
        ),
        draw.section(
            "1. Sort the names by their gaps",
            draw.row(f"The gaps of {start}", draw.cells(example, "blue")),
            draw.text("The dictionary `by_gap` holds all the names for each gap. So one look finds all the names that differ in just that letter."),
            code=draw.block("for name in unused:") + "\n...\n" + draw.block("def gaps(name):"),
        ),
        draw.section(
            "2. Go on in rounds",
            *figures,
            draw.legend(amber="New in this round", blue="Reached before", green="The shortest way"),
            draw.text("A name is taken out of `unused` as soon as it is reached. A longer way to it would be of no use."),
            code=draw.block("while names:"),
        ),
        draw.section("3. The answer", draw.row("The way", draw.cells(way, "green"), joiner="→"), draw.code(f"return {answer}"), code="if other == target:\n    return steps"),
        draw.cost("O(n × L²)", "`n` is the number of names and `L` their length. Each name has `L` gaps, and writing one down takes `L` steps. Each name is reached only once.", "O(n × L²)", "The dictionary holds all the names with gaps."),
        draw.remember(
            "**Fewest steps → breadth-first search,** also when the points are words.",
            "**The trick with the gap** finds neighbours without comparing every pair.",
            "**Look at the rules for a step:** here, swapping two letters counts as one step too.",
        ),
    ]
