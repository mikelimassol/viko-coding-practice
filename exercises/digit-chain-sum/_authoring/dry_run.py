def dry_run(first, second, base):
    def values(node):
        found = []
        while node:
            found.append(node.val)
            node = node.next
        return found

    one, two = values(first), values(second)
    answer = digit_chain_sum(first, second, base)
    out = values(answer)
    figures, carry = [], 0
    for at in range(len(out)):
        a, b = one[at] if at < len(one) else None, two[at] if at < len(two) else None
        total = carry + (a or 0) + (b or 0)
        parts = " + ".join([str(x) for x in (a, b) if x is not None] + [f"{carry} carried"] * bool(carry))
        new, digit = divmod(total, base)
        figures.append(
            draw.row(
                f"Place {at}: {parts} = {total}. {total} ÷ {base} is {new}, with {digit} left over",
                draw.cells(out[: at + 1], "blue", {at: "new"}, green=[at]),
                joiner="→",
                result=f"write {digit}, carry {new}",
            )
        )
        carry = new
    return answer, [
        draw.idea(
            f"This is adding by hand, as you learned it at school: digit by digit, starting with the smallest, and with a **carry** when a sum gets too large. The lists already start with the smallest digit, which is just the order we need.",
            f"The numbers are written in base {base}, so a digit goes from 0 to {base - 1}, and we carry as soon as a sum reaches {base}.",
            "A **linked list** is a chain of nodes. Each node knows its value and the next node, and nothing else. So we can only walk forwards.",
        ),
        draw.section(
            "1. Add the digits one by one",
            draw.row("first", draw.cells(one, "amber"), joiner="→"),
            draw.row("second", draw.cells(two, "amber"), joiner="→"),
            *figures,
            draw.legend(amber="The two numbers", green="New digit", blue="Digits so far"),
            draw.text("`divmod(total, base)` gives both at once: how often the base fits in (the carry), and what is left over (the digit). The loop also goes on while there is a carry left, because it needs a digit of its own."),
            code=draw.block("while first is not None or second is not None or carry:"),
        ),
        draw.section(
            "2. The answer",
            draw.text("`front` is an extra node before the first digit. Thanks to it, every digit is added in the same way. The real list starts at the node after it."),
            draw.code("return " + " → ".join(map(str, out))),
            code="return front.next",
        ),
        draw.cost("O(n)", "`n` is the number of digits of the longer number. Each place is added once.", "O(1)", "There are only a few variables, besides the new list with the result."),
        draw.remember(
            "**Adding by hand: `carry, digit = divmod(total, base)`.**",
            "**Don't forget the last carry.**",
            "**An extra node in front** (a dummy) saves the special case for the first one.",
        ),
    ]
