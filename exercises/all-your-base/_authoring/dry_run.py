def dry_run(input_base, digits, output_base):
    def show(base, given, target):
        size = len(given)
        parts = [f"{digit} × {base ** (size - 1 - i)}" for i, digit in enumerate(given)]
        value = from_digits(given, base)
        _, notes = trace(lambda: to_digits(value, target), "number //= base_to", see=lambda now: (now.number, now.result[-1]))
        one = draw.row(f"The digits in base {base}", draw.cells(given, "blue", {i: f"× {base ** (size - 1 - i)}" for i in range(size)}), result=f"{' + '.join(parts)} = {value}")
        two = draw.table(["Number", f"Divided by {target}", "Rest: a digit"], [[number, number // target, digit] for number, digit in notes])
        return one, two

    answer = rebase(input_base, digits, output_base)
    one, two = show(input_base, digits, output_base)
    own = (3, [2, 1, 0], 2)
    three, four = show(*own)
    return answer, [
        draw.idea(
            "In the number 345, the 3 stands for 3 × 100, the 4 for 4 × 10 and the 5 for 5 × 1. In another base it is the same, only with other place values: in base 2, they are 1, 2, 4, 8 and so on.",
            "So go **over the normal number**. First add up digit × place value. Then cut the number into the digits of the new base: the **rest of a division** by the base is the last digit, and with the result of the division, go on in the same way.",
        ),
        draw.section("1. From digits to a number", one, draw.text("The last digit has the place value 1, because base ** 0 is 1. That is why the code goes through the digits backwards."), code=draw.block("def from_digits(digits, base):")),
        draw.section(
            "2. From the number to the new digits",
            two,
            draw.text("The digits come out from the last to the first, so the list is turned around at the end."),
            draw.code(f"return {answer}"),
            code=draw.block("while number > 0:"),
        ),
        draw.section(
            f"3. A longer example of our own: {own[1]} from base {own[0]} to base {own[2]}",
            three,
            four,
            draw.code(f"return {rebase(*own)}"),
            code="return to_digits(from_digits(digits, from_base), to_base)",
        ),
        draw.cost("O(n + m)", "`n` is the number of digits that are given, and `m` the number of digits that come out. That is as long as the numbers fit normal arithmetic. Huge ones take longer to multiply.", "O(m)", "The new digits."),
        draw.remember(
            "**`% base` gives the last digit, `// base` cuts it off.**",
            "**The number 0 needs a special case.** The loop would give no digits at all.",
            "**Check the input first:** bases from 2, and digits smaller than the base.",
        ),
    ]
