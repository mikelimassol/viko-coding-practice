def dry_run(amounts, circle):
    answer = house_heist_planner(amounts, circle)

    def street(name, houses):
        total, notes = trace(lambda: best_in_row(houses), "before, best = best, max(best, before + amount)", see=lambda now: (now.amount, now.before, now.best))
        rows = [[amount, best, f"{before} + {amount} = {before + amount}", max(best, before + amount)] for amount, before, best in notes]
        taken, i = [], len(houses) - 1
        while i >= 0:
            amount, before, best = notes[i]
            if before + amount > best:
                taken.append(i)
                i -= 1
            i -= 1
        return total, [draw.table([name, "Leave it out", "Visit it", "Best"], rows), draw.row("One way to get it", draw.cells(houses, "grey", green=taken), result=f"= {total}")]

    if circle:
        streets = [("Without the first", amounts[1:]), ("Without the last", amounts[:-1])]
        first = [
            draw.section(
                "1. Cut the circle open",
                draw.row("amounts", draw.cells(amounts, "blue", red=[0, len(amounts) - 1])),
                draw.text("The first and the last house are next to each other here, so at most one of them can be visited. Leave out the first, then leave out the last, and take the better result. Each time, the rest is a normal street."),
                code=draw.block("if circle and len(amounts) > 1:"),
            )
        ]
    else:
        streets, first = [("House", amounts)], []
    results = [street(name, houses) for name, houses in streets]
    return answer, [
        draw.idea(
            "Two houses next to each other can't both be visited. Go along the street and ask at each house: **visit it or leave it out?**",
            "If we leave it out, the best total stays as it was. If we visit it, the house before must be left out, so add it to the best total of **two houses before**. The larger one wins. Only two numbers have to be remembered. This is **dynamic programming**: each best result is built from earlier ones.",
        ),
        *first,
        draw.section(
            f"{len(first) + 1}. Walk along the street",
            *[figure for _, figures in results for figure in figures],
            draw.text("*Leave it out* is the best total so far. *Visit it* adds the amount to the best total from before the last house. In the last picture of each street, the houses of the best way are green."),
            code=draw.block("for amount in amounts:"),
        ),
        draw.section(f"{len(first) + 2}. The answer", *([draw.text(f"The larger one of {results[0][0]} and {results[1][0]}.")] if circle else []), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of houses. Each is looked at once, or twice in a circle.", "O(n)", "For a circle, the two shorter streets are copies. The walk itself needs only two numbers."),
        draw.remember(
            "**Take it or leave it → the better one of two earlier results.**",
            "**Only the last two results count,** so no list is needed.",
            "**A circle becomes two streets.** Don't forget the case of a single house.",
        ),
    ]
