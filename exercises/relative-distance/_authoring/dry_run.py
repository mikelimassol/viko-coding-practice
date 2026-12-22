def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    family = step.names["family_tree"]
    names = script[-1]["run"].split("'")
    start, end = names[1], names[3]
    neighbours = RelativeDistance(family).neighbors
    people = list(dict.fromkeys(person for parent, children in family.items() for person in (parent, *children)))
    parents = {(parent, child) for parent, children in family.items() for child in children}
    edges = []
    for number, one in enumerate(people):
        for two in people[number + 1 :]:
            if two in neighbours[one]:
                edges.append(draw_edge(one, two, label="child" if (one, two) in parents or (two, one) in parents else "siblings"))
    rounds, seen = [[start]], {start}
    while end not in rounds[-1]:
        rounds.append(sorted({other for person in rounds[-1] for other in neighbours[person]} - seen))
        seen |= set(rounds[-1])
    level = {person: number for number, group in enumerate(rounds) for person in group}
    width = max(len(group) for group in family.values())
    figures = []
    for number, group in enumerate(rounds):
        if number == 0:
            text = f"Start with {start}: 0 steps"
        else:
            text = f"{number} step{'s' if number > 1 else ''}: {', '.join(group)}" + (f". {end} is among them" if end in group else "")
        figures.append(
            draw_graph(
                text,
                {person: draw.cell(person, "green" if person == end and level[person] <= number else "amber" if level.get(person, 99) == number else "blue" if level.get(person, 99) < number else "grey", note=str(level[person]) if level.get(person, 99) <= number else "") for person in people},
                edges,
            )
        )
    return answer, [
        draw.idea(
            "Think of the family as a **graph**: people are points, and there is a line between a parent and a child, and between brothers and sisters. The question is then: how many lines are there on the shortest way between two people?",
            "Search in rounds. First everybody who is 1 step away, then everybody who is 2 steps away, and so on. This is **breadth-first search**. The first time we meet the person, the way is the shortest one.",
        ),
        draw.section(
            "1. Draw the lines",
            draw_graph("The family", {person: draw.cell(person, "blue") for person in people}, edges),
            draw.text("Each line is stored in both directions, because we want to walk up as well as down."),
            code=draw.block("for parent, children in family_tree.items():"),
        ),
        draw.section(
            f"2. Search from {start} to {end}",
            *figures,
            draw.legend(amber="Reached in this round", blue="Reached before", green="The person we look for", grey="Not reached"),
            draw.text("The code keeps the people in a **queue**, first in, first out, together with their number of steps. That gives exactly these rounds. `visited` makes sure that nobody comes in twice."),
            code=draw.block("while queue:"),
        ),
        draw.section("3. The answer", draw.code(f"return {answer[0]}")),
        draw.cost("O(p + l)", "`p` is the number of people and `l` the number of lines. In the worst case, everybody is visited once, and every line is looked at from both ends.", "O(p + l)", "The lines, the queue and the set of visited people."),
        draw.remember(
            "**Shortest way, where every step counts the same → breadth-first search.**",
            "**Mark people when they go into the queue,** not when they come out. Otherwise, they get in several times.",
            "**`deque.popleft()`** is quick. `list.pop(0)` has to move everything up.",
        ),
    ]
