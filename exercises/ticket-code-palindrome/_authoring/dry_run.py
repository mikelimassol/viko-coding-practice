def dry_run(code):
    answer, steps = trace(
        lambda: ticket_code_palindrome(code),
        "while left < right and code[left] == code[right]:",
        "if fixed == fixed[::-1]:",
        "return code",
    )
    pairs, tries = [], []
    for now in steps:
        if now.line.startswith("while"):
            same = code[now.left] == code[now.right]
            pairs.append(
                draw.row(
                    f"{code[now.left]} and {code[now.right]} are " + ("the same, so move inwards" if same else "different, so stop here"),
                    draw.cells(code, "plain", {now.left: "left", now.right: "right"}, grey=[*range(now.left), *range(now.right + 1, len(code))], **{"green" if same else "red": [now.left, now.right]}),
                )
            )
        elif now.line.startswith("if"):
            good = now.fixed == now.fixed[::-1]
            tries.append(
                draw.row(
                    f"Without the {'left' if now.extra == now.left else 'right'} one, {code[now.extra]} at position {now.extra}",
                    draw.cells(code, "green" if good else "blue", strike=[now.extra], red=[now.extra]),
                    result=f"{now.fixed} backwards is {now.fixed[::-1]}: " + ("the same" if good else "different"),
                )
            )
    return answer, [
        draw.idea(
            "A **palindrome** reads the same forwards and backwards. So the first character must equal the last, the second the second last, and so on. Two pointers check these pairs from the outside in.",
            "We may delete one character. At the first pair that differs, one of these two **must** be the extra one, because all the pairs outside already match. So there are only two things to try, not one for every character.",
        ),
        draw.section(
            "1. Compare from the outside in",
            *pairs,
            draw.legend(green="Same", red="Different", grey="Already matched"),
            code=draw.block("while left < right and code[left] == code[right]:"),
        ),
        draw.section(
            "2. Take out one of the two",
            draw.text("`code[:extra] + code[extra + 1 :]` is everything before the character plus everything after it. `[::-1]` turns text around."),
            *tries,
            draw.legend(red="Taken out", green="A palindrome", blue="Not a palindrome"),
            code=draw.block("for extra in (left, right):"),
        ),
        draw.section(
            "3. The answer",
            draw.text("One deletion was enough." if answer else "Neither deletion gives a palindrome, so one is not enough: `None`."),
            draw.code(f"return {answer!r}"),
        ),
        draw.cost(
            'O(n)',
            '`n` is the length of the code. The pointers pass each character at most once. After that, at most two copies are built and turned around, and each takes n steps.',
            'O(n)',
            '`fixed` is a copy of the code without one character.',
        ),
        draw.remember(
            "**Two pointers from the outside in** are the usual check for a palindrome.",
            "**Only the first difference matters.** One of those two characters has to go.",
            "**Try the left one first,** so that the answer is always the same if both work.",
        ),
    ]
