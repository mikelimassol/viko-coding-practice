def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    given = script[0]["run"].split("'")[1]
    own = "4573 2"
    result, notes = trace(lambda: Luhn(own), "self.checksum += num", see=lambda now: (now.idx, int(now.digit), now.num, now.idx % 2 == now.cadence))
    digits = [digit for _, digit, _, _ in notes]
    doubled = [index for index, _, _, double in notes if double]
    rows = [[digit, f"{digit} × 2 = {digit * 2}" + (f", minus 9 = {value}" if digit * 2 > 9 else "") if double else "stays", value] for _, digit, value, double in notes]
    return answer, [
        draw.idea(
            "Card numbers are built so that a small calculation finds typing mistakes. Go from the right and **double every second digit**. If the result is more than 9, subtract 9. Add everything up. If the sum ends in 0, the number is valid.",
            "The code goes from the left, which is easier. Which digits are doubled then depends on whether the length is **even or odd**, so it works that out first.",
        ),
        draw.section(
            "1. This sample",
            draw.text(f"{given!r} has only one digit, and that is not allowed. So nothing is added up. The checksum keeps its first value, −1, and that doesn't end in 0."),
            draw.code(f"return {answer[0]}"),
            code="self.checksum = -1",
        ),
        draw.section(
            f"2. A longer example of our own: {own!r}",
            draw.row("Every second digit, counted from the right", draw.cells(digits, "grey", amber=doubled)),
            draw.table(["Digit", "Doubled?", "Counts as"], rows),
            draw.row("Add up", draw.cells([value for _, _, value, _ in notes], "blue"), joiner="+", result=f"= {result.checksum}"),
            draw.text(f"There are {len(digits)} digits, so `cadence` is {len(digits) % 2}, and the digits at the {'odd' if len(digits) % 2 else 'even'} positions, counted from 0, are doubled. {result.checksum} " + ("ends in 0, so the number is valid." if result.valid() else "doesn't end in 0, so the number is not valid.")),
            draw.code(f"return {result.valid()}"),
            code="cadence = length % 2\n" + draw.block("for idx, digit in enumerate(digits):"),
        ),
        draw.cost("O(n)", "`n` is the number of digits. Each is looked at once.", "O(n)", "The text without spaces. The sum itself is only one number."),
        draw.remember(
            "**Minus 9 is the same as adding both digits:** 16 gives 1 + 6 = 7, and 16 - 9 = 7.",
            "**Every second one from the right → look at the length first,** or turn the text around.",
            "**Ends in 0 → `% 10 == 0`.**",
        ),
    ]
