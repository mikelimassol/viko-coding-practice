def dry_run(script):
    answer = []
    for step in play(script, answer):
        pass
    call = script[0]["run"]
    low, high = [int(part.split("=")[1].rstrip(")")) for part in call.split("(")[1].split(", ")]
    biggest = "largest" in call
    rows = []
    for number in palindromes(high, low, reverse=biggest):
        pairs = [(a, number // a) for a in range(low, high + 1) if number % a == 0 and low <= number // a <= high]
        rows.append([number, ", ".join(f"{a} × {b}" for a, b in pairs) or "none", "found" if pairs else "go on"])
        if pairs:
            break
    value, factors = step.names["value"], step.names["factors"]
    return answer, [
        draw.idea(
            f"We look for the {'largest' if biggest else 'smallest'} number that reads the same from both sides and is a product of two factors from {low} to {high}. Making all the products and testing them would be a lot of work, because most of them are no palindromes.",
            f"Turn it around: make the **palindromes in order**, from the {'largest' if biggest else 'smallest'} on, and look for factors. The first one with a pair is the answer, and we can stop at once.",
        ),
        draw.section(
            "1. How to make palindromes",
            draw.text(f"The products lie between {low} × {low} = {low * low} and {high} × {high} = {high * high}. A palindrome is given by its **left half**: 12 gives 1221, or 121 if the middle digit is used only once. So counting the left half up or down gives all of them in order."),
            code=draw.block("def make_palindrome(left_half, even_nd=False):"),
        ),
        draw.section(
            f"2. Try them, from the {'largest' if biggest else 'smallest'} on",
            draw.table(["Palindrome", "Factors", ""], rows),
            draw.text(f"Both factors must be from {low} to {high}." + (" For example, 77 = 7 × 11, but 11 is too large." if biggest and high == 9 else "")),
            code=draw.block("for palindrome in palindromes_found:"),
        ),
        draw.section(
            "3. The answer",
            draw.text("A pair can come twice, once in each order. The test puts each pair in order and counts it once." if len(factors) > 1 else "There is only this one pair."),
            draw.code(f"value = {value}\nfactors = {factors}"),
            code="return (palindrome, factor_pairs)",
        ),
        draw.cost("O(p × f)", "`p` is the number of palindromes that are tried, and `f` the number of possible factors. We nearly always stop early, because the search begins at the right end.", "O(f)", "The pairs of the last palindrome. The palindromes are made one by one and not stored."),
        draw.remember(
            "**Few of one kind, many of the other → go through the few,** and test the condition that is easy to check.",
            "**Search in the right order, and the first hit is the answer.**",
            "**Generators (`yield`)** make only as many values as are needed.",
        ),
    ]
