def dry_run(puzzle):
    answer = solve(puzzle)
    left, right = [side.split("+") for side in puzzle.replace(" ", "").split("==")]
    words = [*left, *right]
    width = max(map(len, words))
    rows = [draw.cells(word.rjust(width).replace(" ", "·"), "blue" if number < len(left) else "green") for number, word in enumerate(words)]
    figures, rows_done, carry, known = [], [], 0, []
    for place in range(width):
        plus = [word[-1 - place] for word in left if place < len(word)]
        minus = [word[-1 - place] for word in right if place < len(word)]
        fresh = sorted(set(plus + minus) - set(known))
        known += fresh
        name = ["ones", "tens", "hundreds"][place]
        if answer is None:
            rows_done.append([name, " + ".join(plus) + " = " + " + ".join(minus), "A and B have different digits, so this is never true"])
            continue
        total = sum(answer[letter] for letter in plus) + carry
        digit = sum(answer[letter] for letter in minus)
        up = (total - digit) // 10
        numbers = " + ".join([str(answer[letter]) for letter in plus] + [f"{carry} carried"] * bool(carry))
        rows_done.append([name, ", ".join(f"{letter} = {answer[letter]}" for letter in fresh) or "nothing new", f"{numbers or 0} = {total}: write {digit}, carry {up}"])
        carry = up
    if answer is None:
        ending = [draw.text("No choice works in the first column, so there is no solution."), draw.code("return None")]
        columns = ["Column", "Must be true", "Result"]
    else:
        solved = [draw.cells("".join(str(answer[letter]) for letter in word).rjust(width).replace(" ", "·"), "blue" if number < len(left) else "green") for number, word in enumerate(words)]
        ending = [draw.grid("With digits", solved), draw.code(f"return {dict(sorted(answer.items()))}")]
        columns = ["Column", "Choose", "Check"]
    letters = len(set("".join(words)))
    return answer, [
        draw.idea(
            f"Each letter stands for a digit, and different letters have different digits. There are {letters} letters here. Trying every way to give them digits works, but with 10 letters there are more than 3 million ways.",
            "So do it like adding by hand: **column by column, from the right**. Choose digits only for the letters of this column, and check the last digit of the sum at once. If it is wrong, all the ways that begin like this are ruled out together.",
            "This is called **backtracking**: go on while it fits, and go back as soon as it doesn't.",
        ),
        draw.section(
            "1. Write the words below each other",
            draw.grid("The puzzle", rows),
            draw.legend(blue="Added up", green="The result"),
            draw.text("In the code, letters of the result count as −1. Then each column must add up to a number that ends in 0. The first letter of a word may not be 0."),
            code="bob = 1 - (idx << 1)  # left side (0) is +1, right right (1) is -1",
        ),
        draw.section(
            "2. Solve it column by column" if answer else "2. Try the only column",
            draw.table(columns, rows_done),
            *([draw.text("The table shows the choices that worked. All the others failed in one of the columns, and the code went on with the next choice.")] if answer else []),
            *ending,
            code="dali, rembrandt = divmod(testsum, 10)",
        ),
        draw.cost("O(10!)", "In the worst case, all 10 digits are tried in every order, about 3.6 million ways. Checking each column at once removes nearly all of them.", "O(1)", "There are at most 10 letters, so the memory has a fixed limit."),
        draw.remember(
            "**Check as early as possible.** A wrong last digit rules out thousands of ways at once.",
            "**The carry goes to the next column,** as in adding by hand.",
            "**At the end, no carry may be left.**",
        ),
    ]
