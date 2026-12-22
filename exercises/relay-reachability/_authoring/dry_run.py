def dry_run(ranges):
    answer, notes = trace(lambda: relay_reachability(ranges), "further = max(further, min(relay + distance, last))", "break", see=lambda now: (now.line, now.relay, now.distance, now.hops, now.reached, now.further, now.last))
    figures, before = [], 0
    for line, relay, distance, hops, reached, further, last in notes:
        if line == "break":
            figures.append(draw.row(f"Relay {relay} is out of reach, and no relay gets further than {reached}. Stop", draw.cells(ranges, "grey", red=[relay], blue=range(reached + 1))))
            break
        after = max(further, min(relay + distance, last))
        step = f"One more hop: now up to relay {reached}. " if hops > before else ""
        before = hops
        figures.append(
            draw.row(
                f"{step}Relay {relay} reaches {distance} further" + (f", up to {after}" if after > further else f". The furthest is still {after}"),
                draw.cells(ranges, "grey", {i: str(i) for i in range(len(ranges))}, blue=range(reached + 1), green=range(reached + 1, after + 1), amber=[relay]),
                result=f"{hops} hop{'s' if hops != 1 else ''}",
            )
        )
    whole = answer[0] == len(ranges) - 1
    return answer, [
        draw.idea(
            "From each relay, the signal can jump up to as many places as its number says. How far does it get, and with how few hops?",
            "Think in waves. With 0 hops, we are at relay 0. With 1 hop, everything up to some relay can be reached, with 2 hops everything up to a later one, and so on. While going through the relays of one wave, note the **furthest relay that any of them reaches**. That is the end of the next wave.",
        ),
        draw.section(
            "1. Wave by wave",
            *figures,
            draw.legend(amber="Here now", blue="Reached with this number of hops", green="Reached with one more hop", grey="Not reached"),
            code=draw.block("for relay, distance in enumerate(ranges):"),
        ),
        draw.section(
            "2. The answer",
            draw.text(f"{'The last relay' if whole else f'Relay {answer[0]}'} is reached, with {answer[1]} hops." + ("" if whole else " The ones behind it are never reached.")),
            draw.code(f"return {answer}"),
            code="return [reached, hops]",
        ),
        draw.cost("O(n)", "`n` is the number of relays. Each is looked at once.", "O(1)", "Only three numbers are remembered."),
        draw.remember(
            "**Fewest jumps → think in waves,** like a breadth-first search without a queue.",
            "**The furthest place is enough.** Everything before it can be reached as well.",
            "**Stop when a wave gets no further,** or you count hops that lead nowhere.",
        ),
    ]
