def dry_run(centre):
    down, figures = {}, []

    def see(now):
        if now.function != "best_way_down":
            return
        station = now.station
        down[id(station)] = now.result
        ways = now.ways
        if ways:
            total = station.val + max(max(ways), sum(ways))
            words = f"route over {station.val}: {station.val} + {f'{ways[0]} + {ways[1]}' if len(ways) == 2 and sum(ways) >= max(ways) else max(ways)} = {total}. Best so far: {now.best}"
        else:
            words = "no station below, so there is no route over it yet"
        figures.append(
            draw_tree(
                f"Station {station.val}: {words}",
                centre,
                lambda node: draw.cell(node.val, "amber" if node is station else "green" if id(node) in down else "grey", note=f"down: {down[id(node)]}" if id(node) in down else ""),
            )
        )

    answer, _ = trace(lambda: best_route_sum(centre), "return", see=see)
    return answer, [
        draw.idea(
            "A route goes up to some station and down again on the other side. So every route has one **highest station**. If we know the best route over each station, the best of all is the largest of them.",
            "For that, each station needs one number from each side: the **best way down**, a path that goes only downwards. Each call works out two things: the best route over its station (kept in `best`), and its own best way down, which it gives to the station above.",
            "The calls start at the bottom: a function that calls itself (**recursion**) first gets the answers for both sides.",
        ),
        draw.section(
            "1. From the bottom to the top",
            *figures,
            draw.legend(amber="This station", green="Finished", grey="Not finished yet"),
            draw.text("*down* is the best sum from that station downwards. It is the value of the station plus the better side, or nothing if both sides are negative: then it is better to stop."),
            code=draw.block("def best_way_down(station):"),
        ),
        draw.section("2. The answer", draw.text("A route needs at least two stations, so a station without any below it is never a route by itself."), draw.code(f"return {answer}")),
        draw.cost("O(n)", "`n` is the number of stations. Each is visited once.", "O(depth)", "Python remembers every open call on the way down, one for each level."),
        draw.remember(
            "**Give one thing up, and note another.** The way down goes to the caller, the best route is kept outside.",
            "**Only one side may go up.** A route can't split in two.",
            "**Negative sums:** leaving a side out counts as 0.",
        ),
    ]
