def dry_run(people, apart):
    answer, notes = trace(lambda: team_seating(people, apart), "row.append(person)", see=lambda now: (list(now.row), now.person))
    ways = [(*before, person) for before, person in notes]
    steps = []
    for way in ways:
        if len(way) == len(people):
            fine = way[0] <= way[-1]
            box = draw.cell(way[-1], "green" if fine else "amber", note="new" if fine else "mirror")
        else:
            dead = not any(other[: len(way)] == way and len(other) > len(way) for other in ways)
            box = draw.cell(way[-1], "red" if dead else "blue")
        steps.append((way[:-1], box))
    order = sorted(people)
    pairs = {frozenset(pair) for pair in apart}
    rows = [[person, ", ".join(other for other in order if other != person and frozenset((person, other)) not in pairs) or "nobody"] for person in order]
    colours = [box["tone"] for _, box in steps]
    legend = {"blue": "Go on"} if "blue" in colours else {}
    legend |= {"green": "Everybody sits: an answer"} if "green" in colours else {}
    legend |= {"amber": "The same row backwards: leave it out"} if "amber" in colours else {}
    legend |= {"red": "Nobody may sit next to this person"} if "red" in colours else {}
    return answer, [
        draw.idea(
            "Fill the row from left to right. After each person, only somebody can follow who is not seated yet and gets along with them. If nobody can, go back and try somebody else. This is called **backtracking**.",
            "A row read backwards is the same seating. So keep only the one whose first name comes before its last name in the alphabet.",
        ),
        draw.section(
            "1. Who may sit next to whom?",
            draw.table(["Person", "Possible neighbours"], rows),
            draw.text("A `frozenset` is a pair without an order: (al, bo) and (bo, al) are the same."),
            code=draw.block("for person in people:"),
        ),
        draw.section(
            "2. Fill the row",
            draw_choices("Each way down is one row", steps),
            draw.legend(**legend),
            code=draw.block("def seat(person):"),
        ),
        draw.section("3. The answer", draw.text("The names were sorted at the start, so the rows come out in order too."), draw.code(f"return {answer}")),
        draw.cost("O(n!)", "`n` is the number of people. There are n choices for the first seat, n - 1 for the next, and so on. Going back at the first pair that doesn't get along saves a lot.", "O(n²)", "The table of possible neighbours. The row itself has only `n` names."),
        draw.remember(
            "**All orders with a rule → backtracking.** Check the rule for each new person, not at the end.",
            "**A set tells at once who is seated.**",
            "**Mirror images: keep one of the two** with a simple comparison.",
        ),
    ]
