def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    line = script[0]["run"]
    clocks = []
    for part in line.split("Clock(")[1:]:
        hour, minute = part.split(")")[0].split(", ")
        clocks.append((int(hour), int(minute)))

    def clean(hour, minute):
        return [[f"{hour}, {minute}", f"{hour} + {minute // 60} = {hour + minute // 60}", (hour + minute // 60) % 24, minute % 60]]

    columns = ["Hour, minute", "Hour with the full hours", "Rest of 24", "Minute: rest of 60"]
    rows = [row for clock in clocks for row in clean(*clock)]
    figures = [draw.table(columns, rows)]
    texts = []
    if ") + " in line or ") - " in line:
        sign = "+" if ") + " in line else "-"
        amount = int(line.split(f") {sign} ")[1].rstrip(")"))
        hour, minute = clocks[0]
        new = minute + amount if sign == "+" else minute - amount
        figures = [draw.text(f"{minute} {sign} {amount} = {new} minutes. Then the clock is tidied up:"), draw.table(columns, clean(hour, new))]
        if new < 0:
            texts.append(draw.text(f"In Python, `{new} // 60` is {new // 60}, because it rounds **down**, and `{new} % 60` is {new % 60}. So going back over midnight works without a special case."))
    if "==" in line:
        texts.append(draw.text("Both clocks show the same time after tidying up, so they are equal."))
    if line.startswith("str"):
        texts.append(draw.text("`str` writes both numbers with two digits: `{:02d}` fills up with a 0."))
    if line.startswith("repr"):
        texts.append(draw.text("`repr` writes the clock as the code that would make it."))
    return answer, [
        draw.idea(
            "A clock goes round: after 23:59 comes 00:00. So 25 hours are 1 o'clock, and 70 minutes are 1 hour and 10 minutes.",
            "Tidy up **once, in one place**. Full hours are taken out of the minutes and added to the hour. Then `%`, the rest of a division, brings the hours back to 0 to 23 and the minutes to 0 to 59. Making a clock, adding and subtracting all use the same method.",
        ),
        draw.section(f"1. {line}", *figures, *texts, code=draw.block("def cleanup(self):")),
        draw.section("2. The answer", draw.code(f"return {answer[0]!r}")),
        draw.cost("O(1)", "There are always the same few calculations, however large the numbers are. A loop that takes away 24 again and again would need more steps for larger numbers.", "O(1)", "Two numbers."),
        draw.remember(
            "**Goes round → `%`,** and `//` for what is carried on.",
            "**Keep the values tidy all the time.** Then comparing two clocks is simple.",
            "**Order matters:** use the minutes for the hour before you cut them down.",
        ),
    ]
