def dry_run(isbn):
    answer = is_valid(isbn)
    signs = list(isbn.replace("-", ""))
    values = [10 if sign == "X" else int(sign) for sign in signs]
    weights = list(range(10, 0, -1))
    products = [a * b for a, b in zip(values, weights, strict=True)]
    total = sum(products)
    return answer, [
        draw.idea(
            "The last sign of an ISBN is a **check digit**. It is chosen so that a certain sum can be divided by 11. If somebody mistypes one digit or swaps two, the sum no longer fits.",
            "For the sum, multiply the first digit by 10, the second by 9, and so on down to 1. If the rest of the division by 11 is 0, the number is valid. The last sign can also be an X, which stands for 10.",
        ),
        draw.section(
            "1. Clean it and check the form",
            draw.row(f"{isbn} without the dashes", draw.cells(signs, "blue")),
            draw.text("There must be 10 signs, and all of them digits. An X is only allowed at the end, where it has been replaced by 10 already."),
            code=draw.block("chars = list(isbn.replace('-', ''))", "return False"),
        ),
        draw.section(
            "2. Multiply and add up",
            draw.grid("Digit, times its weight, gives", [draw.cells(values, "blue"), draw.cells(weights, "grey"), draw.cells(products, "green")]),
            draw.text(f"Together {total}. {total} = 11 × {total // 11}" + (f" + {total % 11}, so the rest is {total % 11} and not 0. The number is not valid." if total % 11 else ", so the rest is 0. The number is valid.")),
            draw.code(f"return {answer}"),
            code="return sum(int(char) * idx for char, idx in zip(chars, indices)) % 11 == 0",
        ),
        draw.cost("O(n)", "`n` is the number of signs in the input. A valid ISBN always has 10 digits, but the input can be longer.", "O(n)", "The list of signs."),
        draw.remember(
            "**Check the form first, then calculate.** Otherwise `int` fails on a letter.",
            "**`zip` puts digits and weights together,** without an index.",
            "**The rest is 0 → it can be divided.**",
        ),
    ]
