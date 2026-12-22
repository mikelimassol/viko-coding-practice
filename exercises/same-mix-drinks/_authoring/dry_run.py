def dry_run(menu):
    answer, steps = trace(lambda: same_mix_drinks(menu), "for name, portions in menu:", "return [names for names in groups.values() if len(names) > 1]")
    figures = []
    for (name, portions), now in zip(menu, steps[1:]):
        key = tuple(sorted(portions))
        at = list(now.groups).index(key)
        new = len(now.groups[key]) == 1
        figures.append(draw.row(f"{name}: sorted, its portions are the key", draw.cells(key, "blue"), result="a new group" if new else f"the same key as {now.groups[key][0]}"))
        figures.append(draw.row("groups", draw.cells([" + ".join(names) for names in now.groups.values()], "grey", green=[at])))
    return answer, [
        draw.idea(
            "Two drinks are the same mix if they have the same portions, in any order. If we **sort the portions**, two equal mixes look exactly alike. So the sorted portions are a key for the group.",
            "A dictionary maps each key to the names of its drinks. A key can't be a list, because lists can change. So the sorted list becomes a **tuple**, which can't.",
        ),
        draw.section(
            "1. Put every drink into its group",
            *figures,
            draw.legend(blue="The key", green="The group it joins", grey="Other groups"),
            code=draw.block("for name, portions in menu:"),
        ),
        draw.section(
            "2. Keep the groups with more than one drink",
            draw.table(["Group", "Drinks", "Keep?"], [[" + ".join(names), len(names), "yes" if len(names) > 1 else "no"] for names in steps[-1].groups.values()]),
            draw.text("A dictionary keeps its keys in the order in which they were added, so the groups come out in the order of the menu."),
            draw.code(f"return {answer}"),
            code="return [names for names in groups.values() if len(names) > 1]",
        ),
        draw.cost("O(d × p log p)", "`d` is the number of drinks and `p` the number of portions in one. Sorting p portions takes `p log p` steps, and we do it for each drink. Comparing every drink with every other one would be `O(d²)`.", "O(d × p)", "The keys hold all the portions."),
        draw.remember(
            "**Same things in another order? Sort them and use that as the key.**",
            "**Keys must not change,** so use a tuple, not a list.",
            "**A set would be wrong here:** it forgets that a drink has two portions of milk.",
        ),
    ]
