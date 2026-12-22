def dry_run(fuel, needed):
    gains = [a - b for a, b in zip(fuel, needed, strict=True)]
    enough = sum(gains) >= 0
    _, notes = trace(lambda: fuel_loop(fuel, needed), "if tank < 0:", see=lambda now: (now.station, now.tank, now.start))
    answer = fuel_loop(fuel, needed)
    rows = [[station, start, f"{gains[station]:+}", tank, f"empty on the way, so start at {station + 1} instead" if tank < 0 else "go on"] for station, tank, start in notes]
    sections = [
        draw.idea(
            "At each station we get some fuel and need some to reach the next one. Only the **difference** matters. If all the differences together are below 0, no start can work, because there is too little fuel in total.",
            "If there is enough, one start works, and one walk finds it. When the tank runs empty between the start and here, then **none of the stations in between** works either. We came to each of them with 0 or more in the tank. Starting there, with an empty tank, would be no better. So the next candidate is the station behind.",
        ),
        draw.section(
            "1. Is there enough in total?",
            draw.row("Fuel minus need", draw.cells([f"{gain:+}" for gain in gains], "blue", {i: f"station {i}" for i in range(len(gains))}), result=f"together {sum(gains):+}"),
            draw.text(f"{sum(fuel)} is at least {sum(needed)}, so it can work." if enough else f"There is only {sum(fuel)}, but {sum(needed)} is needed. No start can work."),
            *([] if enough else [draw.code("return None")]),
            code=draw.block("if sum(fuel) < sum(needed):"),
        ),
    ]
    if enough:
        sections += [
            draw.section(
                "2. One walk",
                draw.table(["Station", "Start", "Difference", "Tank after", ""], rows),
                code=draw.block("for station in range(len(fuel)):"),
            ),
            draw.section(
                "3. The answer",
                draw.text(f"From station {answer} to the end, the tank is never empty. The part before it needs fuel that we have left over, because the total is not below 0. So the loop works without checking it again."),
                draw.code(f"return {answer}"),
            ),
        ]
    return answer, [
        *sections,
        draw.cost("O(n)", "`n` is the number of stations. There is one walk, not one for each start.", "O(1)", "Only the start and the tank are remembered."),
        draw.remember(
            "**One failure rules out many starts at once.** That turns O(n²) into O(n).",
            "**Check the total first.** Then the walk doesn't have to go round.",
            "**Set the tank back to 0** when the start moves.",
        ),
    ]
