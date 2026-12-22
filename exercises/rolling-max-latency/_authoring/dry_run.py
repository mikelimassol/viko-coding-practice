def dry_run(readings, window):
    answer, steps = trace(
        lambda: rolling_max_latency(readings, window),
        "while candidates and candidates[-1][1] <= latency:",
        "candidates.append((second, latency))",
        "highest.append(candidates[0][1])",
        "return highest",
    )
    figures, before = [], []
    for now in steps:
        if now.line.startswith("while") and (not figures or start_second != now.second):
            before, start_second = list(now.candidates), now.second
            figures.append(draw.text(f"**Second {now.second}: latency {now.latency}**"))
        elif now.line.startswith("highest"):
            everyone = before + [(now.second, now.latency)]
            stay = set(now.candidates)
            too_low = [i for i, c in enumerate(everyone) if c not in stay and c[1] <= now.latency]
            too_old = [i for i, c in enumerate(everyone) if c not in stay and i not in too_low]
            reasons = []
            if too_low:
                reasons.append(f"{', '.join(str(everyone[i][1]) for i in too_low)} can never be the highest again, because {now.latency} is later and at least as high")
            if too_old:
                reasons.append(f"second {', '.join(str(everyone[i][0]) for i in too_old)} is too old: {now.second} - {everyone[too_old[0]][0]} is not under {window}")
            figures.append(
                draw.row(
                    "candidates: " + ("; ".join(reasons) or "nobody has to leave"),
                    draw.cells(
                        [c[1] for c in everyone],
                        "blue",
                        {i: f"second {c[0]}" for i, c in enumerate(everyone)},
                        strike=too_low + too_old,
                        green=[everyone.index(now.candidates[0])],
                        red=too_low + too_old,
                    ),
                    result=f"the highest is the first one: {now.candidates[0][1]}",
                )
            )
    return answer, [
        draw.idea(
            f"For each reading we want the highest latency of the last {window} seconds. Looking at the whole window again every time is slow.",
            "The trick: a reading that is **earlier and not higher** than another can never be the highest again, because the later one stays in the window longer. So we throw it away. What is left always goes from high to low, and the highest is simply the first one.",
            "`candidates` is a **deque** (say \"deck\"), a list where adding and removing is fast at both ends. We remove low readings at the back and old ones at the front.",
        ),
        draw.section(
            "1. Keep only the readings that can still win",
            *figures,
            draw.legend(green="The highest now", blue="Could become the highest", red="Thrown away"),
            code=draw.block("for second, latency in readings:"),
        ),
        draw.section("2. The answer", draw.code(f"return {answer}")),
        draw.cost(
            'O(n)',
            '`n` is the number of readings. There is a loop inside the loop, which looks like `O(n²)`. But every reading is added once and removed at most once, so all the inner rounds together are at most n.',
            'O(n)',
            'If the readings only go down, nobody is thrown away at the back, and `candidates` can hold all the readings in the window.',
        ),
        draw.remember(
            "**Out at the back:** readings that are not higher than the new one.",
            "**Out at the front:** readings that are too old.",
            "**It is fast** because each reading is added once and removed at most once, although there is a loop inside the loop.",
        ),
    ]
