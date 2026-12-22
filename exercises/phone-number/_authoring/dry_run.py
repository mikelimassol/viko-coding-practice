def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    raw = eval(script[0]["run"].split("PhoneNumber(")[1].split(")\n")[0].rsplit("'", 1)[0] + "'")
    phone = PhoneNumber(raw)
    kept = phone.number
    dropped = [i for i, c in enumerate(raw) if not c.isdigit()]
    parts = [
        draw.section(
            "1. Throw away the decoration",
            draw.text("`re.sub(pattern, '', number)` replaces every character that fits the pattern by nothing. Square brackets mean *one of these*. `+-.` inside them is a range: every character from `+` to `.`, which are `+`, `,`, `-` and `.`"),
            draw.row("As given", draw.cells(raw.replace(" ", "␣"), "blue", strike=dropped, red=dropped)),
            draw.row("What is left", draw.cells(kept, "green"), result=f"{len(kept)} digits"),
            draw.legend(red="Thrown away", blue="Kept"),
            code="preprocess = re.sub(r'[() +-.]', '', number)",
        ),
        draw.section(
            "2. Check the rules",
            draw.text("Counting from the end (`-10`, `-7`) works with and without the 1 for the country in front."),
            draw.table(
                ["Rule", "Here", "Fine?"],
                [
                    ["10 digits, or 11 that start with 1", len(kept), "yes"],
                    ["The area code starts with 2 to 9", kept[-10], "yes"],
                    ["The exchange code starts with 2 to 9", kept[-7], "yes"],
                ],
            ),
            draw.text("If a rule is broken, a `ValueError` says which one."),
            code=draw.block("def _normalize(self, number):"),
        ),
    ]
    if "pretty" in script[-1]["run"]:
        parts.append(
            draw.section(
                "3. Print it nicely",
                draw.row("The three parts", [draw.cell(phone.area_code, "blue", note="area_code"), draw.cell(phone.exchange_code, "amber", note="exchange_code"), draw.cell(phone.subscriber_number, "green", note="subscriber")]),
                draw.text("An f-string puts the values in the places with curly brackets."),
                draw.code(f"number.pretty() = {answer[-1]!r}"),
                code=draw.block("def pretty(self):"),
            )
        )
    else:
        parts.append(draw.section("3. The answer", draw.code(f"number = {answer[-1]!r}")))
    return answer, [
        draw.idea(
            "People write phone numbers in many ways. First **clean**: throw away brackets, dots, spaces and dashes. Then **check** what is left, one rule after another. Only then use it.",
            "It all happens in `__init__`, so a `PhoneNumber` that exists is always a valid one.",
        ),
        *parts,
        draw.cost("O(n)", "`n` is the length of the text. It is read a few times. After cleaning, at most 11 digits are left.", "O(n)", "The cleaned number is a new text."),
        draw.remember(
            "**Clean, check, use.** In this order, the rules stay simple.",
            "**Raise a clear error for each rule,** so that the caller knows what is wrong.",
            "**Negative positions** count from the end.",
        ),
    ]
