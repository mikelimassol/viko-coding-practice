def dry_run(delays, links, start):
    figures = []

    def picture(label, arrivals, now=None, later=False):
        return draw_graph(
            label,
            {server: draw.cell(server, "amber" if server == now else "green" if arrivals[server] is not None else "grey", note=f"at {arrivals[server]}" if arrivals[server] is not None else f"delay {delays[server]}") for server in range(len(delays))},
            [draw_edge(a, b, label=str(time), arrow=True) for a, b, time in links],
        )

    def see(now):
        return now.line, now.now, now.server, list(now.arrivals), sorted(now.coming)

    answer, notes = trace(lambda: network_latency(delays, links, start), "arrivals[server] = now", "continue", see=see)
    for line, now, server, arrivals, coming in notes:
        if line == "continue":
            figures.append(draw.text(f"At {now}, the alert comes to server {server} again. It has been there since {arrivals[server]}, so nothing happens."))
            continue
        arrivals[server] = now
        figures.append(picture(f"At {now}, the alert reaches server {server}", arrivals, server))
        sent = [(other, time) for a, other, time in links if a == server and arrivals[other] is None]
        waits = [f"server {other} at {now} + {delays[server]} + {time} = {now + delays[server] + time}" for other, time in sent]
        figures.append(draw.text(f"It works for {delays[server]}, then sends the alert on: " + ", ".join(waits) + "." if waits else "From here, it goes to nobody new."))
    return answer, [
        draw.idea(
            "When does the alert reach each server? It can take several ways, and the earliest one counts. So follow it **in the order of time**: always look at the alert that arrives next.",
            "When that one arrives, no other can be earlier, because every other alert on its way arrives later, and going on only takes more time. So this time is final. This is **Dijkstra's method**. A **heap** always gives the next arrival.",
        ),
        draw.section(
            "1. The servers",
            picture(f"The number on an arrow is its time. The alert starts at server {start}", [None] * len(delays), start),
            draw.text("A server first works for its own delay, and only then sends the alert on."),
            code=draw.block("for a, b, time in links:"),
        ),
        draw.section(
            "2. Follow the alert in the order of time",
            *figures,
            draw.legend(amber="Reached now", green="Reached before", grey="Not reached"),
            code=draw.block("while coming:"),
        ),
        draw.section("3. The answer", draw.text("A server that is never reached keeps `None`." if None in answer else "All the servers are reached."), draw.code(f"return {answer}")),
        draw.cost("O((s + l) log l)", "`s` is the number of servers and `l` the number of links. Each link puts at most one alert into the heap, and that takes about `log l` steps.", "O(s + l)", "The list of links for each server, the heap and the times."),
        draw.remember(
            "**Shortest way, where steps take different times → Dijkstra with a heap.**",
            "**Final when it comes out of the heap,** not when it goes in.",
            "**Skip what comes out a second time.** It is a slower way to the same place.",
        ),
    ]
