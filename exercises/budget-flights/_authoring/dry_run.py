def dry_run(flights, start, goal, max_stops):
    cities = list(dict.fromkeys(city for a, b, _ in flights for city in (a, b)))
    answer, notes = trace(
        lambda: budget_flights(flights, start, goal, max_stops),
        "prices = cheaper",
        see=lambda now: (now.count, dict(now.prices), dict(now.cheaper)),
    )
    figures, best = [], None
    for count, prices, cheaper in notes:
        rows = []
        for a, b, price in flights:
            if a not in prices:
                rows.append([f"{a} → {b}", price, f"{a} can't be reached yet"])
            else:
                total = prices[a] + price
                known = prices.get(b)
                rows.append([f"{a} → {b}", price, f"{prices[a]} + {price} = {total}" + ("" if known is None else f", before: {known}")])
        figures.append(draw.table([f"With {count} flight{'s' if count > 1 else ''}", "Price", "Total at the end"], rows))
        figures.append(
            draw.row(
                "The lowest prices now",
                [draw.cell(cheaper.get(city, "–"), "grey" if city not in cheaper else "green" if cheaper[city] != prices.get(city) else "blue", note=city) for city in cities],
            )
        )
        if goal in cheaper and (best is None or cheaper[goal] < best[0]):
            best = [cheaper[goal], count]
            figures.append(draw.text(f"{goal} costs {best[0]} with {count} flight{'s' if count > 1 else ''}. That is the best so far."))
        elif goal in cheaper:
            figures.append(draw.text(f"{goal} is not cheaper than {best[0]}, so the trip with fewer flights stays the best."))
    return answer, [
        draw.idea(
            f"With at most {max_stops} stop{'s' if max_stops != 1 else ''}, a trip has at most {max_stops + 1} flights. So work in rounds: what is the lowest price to each city with **1 flight**, then with at most 2, and so on?",
            "Each round takes the prices of the round before and adds one flight. This is the **Bellman-Ford** method. Always going on from the cheapest city would not be enough here, because a cheap way can have too many stops.",
        ),
        draw.section(
            "1. The flights",
            draw_graph("The flights and their prices", {city: draw.cell(city, "green" if city == goal else "blue" if city == start else "plain") for city in cities}, [draw_edge(a, b, label=str(price), arrow=True) for a, b, price in flights]),
            draw.legend(blue="Start", green="Goal"),
            code="prices = {start: 0}",
        ),
        draw.section(
            "2. One more flight in each round",
            *figures,
            draw.legend(green="New or cheaper", blue="As before", grey="Not reached"),
            draw.text("`cheaper` is a copy. The loop reads only the old prices, so one round can't add two flights in a row."),
            code=draw.block("for count in range(1, max_stops + 2):"),
        ),
        draw.section("3. The answer", draw.text("The price, and the number of flights."), draw.code(f"return {answer}")),
        draw.cost("O(k × f)", "`k` is the number of stops that are allowed and `f` the number of flights. Every round looks at every flight once.", "O(c)", "One price for each of the `c` cities, twice."),
        draw.remember(
            "**Cheapest way with a limited number of steps → rounds,** one step for each (Bellman-Ford).",
            "**Read from the old copy, write into the new one.**",
            "**`<` and not `<=`:** at the same price, fewer flights win.",
        ),
    ]
