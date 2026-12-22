def dry_run(number):
    answer = say(number)
    own = 52417
    result, notes = trace(lambda: say(own), "if number < 0:", see=lambda now: int(now.number))
    how = []
    for part in notes:
        if part >= 1000:
            how.append([f"{part:,}", f"{part // 1000} thousand and {part % 1000}", say(part)])
        elif part >= 100:
            how.append([part, f"{part // 100} hundred and {part % 100}", say(part)])
        elif part >= 20:
            how.append([part, f"{part // 10 * 10} and {part % 10}", say(part)])
        else:
            how.append([part, "in the list", say(part)])
    return answer, [
        draw.idea(
            "How do we say 52,417? *Fifty-two* thousand, *four hundred seventeen*. The part before the thousand is said like a normal small number, and so is the rest. So the function can **call itself** for both parts. This is called **recursion**.",
            "Only the small numbers have words of their own: everything below 20, and the tens. All the others are put together from them.",
        ),
        draw.section("1. This sample", draw.text(f"{number} is below 20, so it stands in the list."), draw.code(f"return {answer!r}"), code=draw.block("if number < 20:")),
        draw.section(
            f"2. A larger example of our own: {own:,}",
            draw.table(["Called with", "Cut into", "Result"], how),
            draw.text("`//` gives the part before the thousand, and `%` the rest. The first line is finished last: it waits for the others."),
            draw.code(f"return {result!r}"),
            code=draw.block("if number < mega:") + "\n...\n" + "return small[number // 100] + ' hundred ' + say(number % 100)\n...\nreturn tens[number // 10 * 10] + '-' + small[number % 10]",
        ),
        draw.cost("O(log n)", "`n` is the number. The work depends on how many digits it has, and that is log n. With the limit of a trillion, there are at most 12.", "O(log n)", "The words, and the open calls."),
        draw.remember(
            "**The same thing on a smaller scale → recursion.**",
            "**Cut with `//` and `%`** at a thousand, a million and a billion.",
            "**Leave out the zero:** 100 is *one hundred*, not *one hundred zero*. That is why the rest 0 has its own `if`.",
        ),
    ]
