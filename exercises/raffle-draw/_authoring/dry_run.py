def dry_run(script):
    answer = []
    for step in play(script, answer):
        raffle = step.names["raffle"]
    names, last = raffle._names, raffle._last
    rows = [[name, end - begin, f"{begin + 1} to {end}" if end > begin else "none", end] for name, begin, end in zip(names, [0, *last], last)]
    figures = []
    for line, winner in zip([s["run"] for s in script if s["check"]], answer):
        number = int(line.split("(")[1][:-1])
        at = names.index(winner)
        figures.append(
            draw.row(
                f"Ticket {number}: the first one that is at least {number}",
                draw.cells([f"{end}" for end in last], "grey", dict(enumerate(names)), red=range(at), green=[at]),
                result=f"position {at}: {winner}",
            )
        )
    return answer, [
        draw.idea(
            "Somebody with more tickets should win more often. Writing each name on every ticket would need a huge list.",
            "It is enough to store **the last ticket number of each player**. Everybody owns the numbers after the player before them, up to their own last one. These numbers only go up, so the list is sorted, and **binary search** can find the owner of a ticket.",
        ),
        draw.section(
            "1. Work out the last number of each player",
            draw.table(["Player", "Tickets", "Numbers", "Last number"], rows),
            draw.text("`accumulate` adds up as it goes: each value is the sum of all the tickets so far."),
            code="self._last = list(accumulate(tickets for _, tickets in players))",
        ),
        draw.section(
            "2. Find the owner of a ticket",
            draw.text("`bisect_left(list, number)` returns the first position whose value is not less than the number. It looks in the middle and halves the list each time."),
            *figures,
            draw.legend(green="The owner", red="Too low", grey="Not the first one"),
            draw.text("Somebody without tickets has the same last number as the player before. `bisect_left` takes the first of the two, so they never win."),
            code=draw.block("def winner(self, number):"),
        ),
        draw.cost("O(log n)", "`n` is the number of players. That is for each draw, because the search halves the list. Building the list takes `O(n)`, once.", "O(n)", "There is one name and one number for each player. The number of tickets doesn't matter."),
        draw.remember(
            "**Random choice with weights: running totals and binary search.**",
            "**`bisect_left`** finds the first value that is large enough.",
            "**Store the borders, not every ticket.**",
        ),
    ]
