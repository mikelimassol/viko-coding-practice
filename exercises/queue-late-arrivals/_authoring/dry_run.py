def dry_run(script):
    answer, figures = [], []
    for step in play(script, answer, "if waiting >= 0 and queue[waiting][0] > late[arriving][0]:", "return"):
        if not step.notes:
            continue
        for now, after in zip(step.notes, step.notes[1:]):
            newcomer = now.late[now.arriving]
            move = after.arriving == now.arriving
            if move:
                person = now.queue[now.waiting]
                why = f"{person[1]} ({person[0]}) comes after {newcomer[1]} ({newcomer[0]}), so {person[1]} moves to the free place"
            elif now.waiting < 0:
                why = f"Nobody is left to compare with, so {newcomer[1]} ({newcomer[0]}) takes the free place"
            else:
                person = now.queue[now.waiting]
                why = f"{person[1]} ({person[0]}) does not come after {newcomer[1]} ({newcomer[0]}), so {newcomer[1]} takes the free place"
            notes = {now.place: "place"}
            if now.waiting >= 0:
                notes[now.waiting] = "waiting"
            figures.append(
                draw.row(
                    why,
                    draw.cells(
                        [f"{p[0]} {p[1]}" if p else "free" for p in after.queue],
                        "grey",
                        notes,
                        blue=range(now.waiting + 1),
                        green=range(now.place, len(after.queue)),
                    ),
                )
            )
            left = [f"{p[0]} {p[1]}" for p in now.late[: after.arriving + 1]]
            figures.append(draw.code(f"still to arrive: {', '.join(left) or 'nobody'}"))
    return answer, [
        draw.idea(
            "Two sorted lines of people become one. The queue has free places (`None`) **at the end**, exactly as many as there are late arrivals.",
            "Filling from the front would overwrite people who are still waiting. So we fill **from the back**: of the two last people, the one with the higher number goes to the last free place. That place is always free or already moved.",
        ),
        draw.section(
            "1. Fill the queue from the back",
            *figures,
            draw.legend(blue="Not moved yet", green="In the right place", grey="Free, or already moved away"),
            draw.text("All the late arrivals have a place now. Whoever is left at the front was in the right place from the start, so the loop can stop."),
            code=draw.block("while arriving >= 0:"),
        ),
        draw.section(
            "2. The result",
            draw.text("The function returns nothing. It changes the list it was given, which is called *in place*."),
            draw.code(f"queue = {answer[-1]}"),
        ),
        draw.cost(
            'O(n)',
            '`n` is the length of the queue. Every round fills one place, and there are n places at most.',
            'O(1)',
            'People are moved inside the list that is already there. Only three positions are remembered.',
        ),
        draw.remember(
            "**Merge from the back** when the free space is at the back.",
            "**`>` and not `>=`:** with equal numbers, the late arrival stays behind the one who was already there.",
            "**`waiting >= 0` must be checked first.** Position -1 would be the last place in Python, not an error.",
        ),
    ]
