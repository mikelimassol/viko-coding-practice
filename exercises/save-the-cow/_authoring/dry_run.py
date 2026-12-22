def dry_run(script):
    answer, rows = [], []
    for step in play(script, answer, "self.update_status()"):
        game = step.names["game"]
        for now in step.notes:
            hit = now.char in game.guesses
            rows.append([now.char, "yes" if hit else "no", " ".join(now.self.masked_word)])
    left = game.remaining_guesses
    if rows:
        lives = 9
        for row in rows:
            lives -= row[1] == "no"
            row.append(lives if lives >= 0 else "below 0: lost, set back to 0")
        part = draw.section(
            "2. Guess letter by letter",
            draw.table(["Guess", "In the word?", "Shown", "Guesses left"], rows),
            draw.text("None of these letters is in *loot*, so nothing is uncovered. You may be wrong nine times. The tenth wrong guess takes the number below 0, and the game is lost."),
            code=draw.block("def update_remaining_guesses(self, char):") + "\n...\n" + draw.block("def update_status(self):"),
        )
    else:
        part = draw.section(
            "2. What a guess would do",
            draw.text("This sample only looks at a new game. A guess that is right would be remembered in `guesses`, and then the shown word is made again. A wrong letter costs one guess, and so does a letter you had already."),
            draw.row("After guessing o", [draw.cell(c if c == "o" else "_", "green" if c == "o" else "grey") for c in game.word]),
            code=draw.block("def update_masked_word(self):"),
        )
    checks = [[line["run"], answer[i]] for i, line in enumerate([s for s in script if s["check"]])]
    return answer, [
        draw.idea(
            "The game remembers four things: the word, the letters guessed right, the number of wrong guesses that are left, and the **status**. Every guess goes through the same three steps: count it, uncover letters, and check whether the game is over.",
            "An `Enum` is a fixed list of names, here `WIN`, `LOSE` and `ONGOING`. With text, a typing mistake such as `'wni'` would go unnoticed.",
        ),
        draw.section(
            "1. Start a game",
            draw.row("The word is hidden", draw.cells("_" * len(game.word), "grey"), result="9 guesses left, ongoing"),
            code=draw.block("def __init__(self, word):"),
        ),
        part,
        draw.section("3. The answers", draw.table(["Asked", "Answer"], checks)),
        draw.cost("O(w × g)", "`w` is the length of the word and `g` the number of letters guessed right. After each guess, every letter of the word is looked up in that list. Both are small.", "O(w)", "The word, the shown word and the letters guessed right are kept."),
        draw.remember(
            "**Update the state in a fixed order:** count, uncover, then decide whether the game is over.",
            "**Refuse guesses after the end** with an error, as the first thing in `guess`.",
            "**Use an `Enum`** for a value that can be one of a few names.",
        ),
    ]
