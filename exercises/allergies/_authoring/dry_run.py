def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    line = script[0]["run"]
    score = int(line.split("Allergies(")[1].split(")")[0])
    items = Allergies._allergies
    bits = [score >> i & 1 for i in range(8)]
    whole = "lst" in line
    asked = range(8) if whole else [0]
    pictures = [draw.row(f"The score {score} in binary, with eggs on the right", [draw.cell(bits[i], "green" if bits[i] else "grey", note=items[i]) for i in range(7, -1, -1)])]
    rows = [[items[i], f"1 << {i} = {1 << i}", f"{score:08b} & {1 << i:08b} = {score & 1 << i:08b}", "yes" if bits[i] else "no"] for i in asked]
    parts = [
        draw.section(
            "1. Look at one digit",
            *pictures,
            draw.table(["Allergy", "Its number", "Compare the digits", "Allergic?"], rows),
            draw.text("`1 << i` moves the 1 by i places to the left: a number with a single 1 in it. `&` keeps a 1 only where **both** numbers have one. So the result is 0 unless that digit is 1 in the score."),
            code=draw.block("def allergic_to(self, item):"),
        )
    ]
    if whole:
        parts.append(draw.section("2. Collect all of them", draw.text("Ask the same question for each of the eight, and keep those with a yes."), draw.code(f"{line} = {answer[0]}"), code=draw.block("def lst(self):")))
    else:
        parts.append(draw.section("2. The answer", draw.text("`bool` turns 0 into `False` and any other number into `True`."), draw.code(f"{line} = {answer[0]}")))
    return answer, [
        draw.idea(
            "Each allergy has a number that is twice the one before: 1, 2, 4, 8 and so on. The score is the sum of the ones a person has.",
            "In **binary**, where there are only the digits 0 and 1, each of these numbers is a single 1 in its own place. So the score is really a row of eight switches, one for each allergy. We only have to look at the right switch.",
        ),
        *parts,
        draw.cost("O(1)", "There are always eight allergies, so there are at most eight looks.", "O(1)", "Only the score is stored."),
        draw.remember(
            "**Is switch i on? `number & 1 << i`.**",
            "**A number can be a set of yes and no answers,** one in each binary digit.",
            "**Scores above 255** have more switches. They belong to no allergy in the list, so they are ignored.",
        ),
    ]
