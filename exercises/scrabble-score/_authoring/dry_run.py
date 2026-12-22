def dry_run(word):
    answer = score(word)

    def picture(text):
        return draw.row(
            f"{text}: the points of each letter",
            draw.cells(text.lower(), "blue", {i: str(POINTS[c]) for i, c in enumerate(text.lower())}),
            result=(" + ".join(str(POINTS[c]) for c in text.lower()) + f" = {score(text)}") if len(text) > 1 else f"{score(text)}",
        )

    return answer, [
        draw.idea("Each letter has a fixed number of points. A dictionary answers *how much is this letter worth?* in one step. Add up the answers."),
        draw.section(
            "1. Add up the letters",
            picture(word),
            draw.code(f"return {answer}"),
            draw.text(("`lower()` turns A into a, so capitals need no entries of their own. " if word.isupper() else "") + "A longer word of our own:"),
            picture("Quiz"),
            draw.text("If the word holds anything but letters, `isalpha()` is false and the score is 0. An empty word gives 0 too."),
            code=draw.block("def score(word):"),
        ),
        draw.cost("O(n)", "`n` is the length of the word. Each letter is looked up once.", "O(1)", "The table always has 26 entries, and the sum is one number. (`lower()` makes a short copy of the word.)"),
        draw.remember(
            "**A fixed value for each letter? Dictionary.**",
            "**`sum(... for ...)`** adds up without a list in between.",
        ),
    ]
