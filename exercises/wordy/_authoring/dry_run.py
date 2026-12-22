def dry_run(question):
    solved = answer(question)

    def picture(text):
        words = text[8:-1].split()
        value = int(words[0])
        figures = [draw.row(f"Take the first number: {value}", draw.cells(words, "grey", green=[0]))]
        at = 1
        while at < len(words):
            end = at
            while not words[end].lstrip("-").isdigit():
                end += 1
            name, second = " ".join(words[at:end]), int(words[end])
            result = VALID_OPERATIONS[name](value, second)
            figures.append(draw.row(f"Read up to the next number: {name}, {second}", draw.cells(words, "grey", blue=range(at, end), green=[end]), result=f"{value} {name} {second} = {result}"))
            value, at = result, end + 1
        return figures

    own = "What is 3 plus 2 multiplied by 3?"
    return solved, [
        draw.idea(
            "The question is read like a person would read it aloud: a number, then again and again an operation and the next number. The result so far is kept in `main_value`.",
            "The calculation goes strictly **from left to right**. Multiplication does not come first here, unlike in normal maths.",
            "`VALID_OPERATIONS` maps the words to functions. `add`, `mul` and the others are Python's `+`, `*` and so on in the form of functions, so they can be stored in a dictionary.",
        ),
        draw.section(
            "1. Cut out the words",
            draw.text("`question[8:-1]` leaves out *What is* at the start and the question mark at the end. The list is reversed, because `pop()` takes words from the end, and that is quick."),
            draw.code(f"{question!r}[8:-1].split() = {question[8:-1].split()}"),
            code="words = question[8:-1].strip().lower().split()\nwords.reverse()",
        ),
        draw.section(
            "2. Calculate step by step",
            *picture(question),
            draw.text("No words are left, so the loop never runs, and the first number is the answer. A longer question of our own: *" + own + "*"),
            *picture(own),
            draw.legend(green="A number", blue="The operation", grey="Not read, or done"),
            draw.text("An operation can have two words, such as *multiplied by*. So words are collected until one of them is a number."),
            code=draw.block("main_value = VALID_OPERATIONS[operation](main_value, second_value)"),
        ),
        draw.section("3. The answer", draw.text("A word that makes no sense, or a missing number, raises a `ValueError`."), draw.code(f"return {solved}")),
        draw.cost("O(n)", "`n` is the number of words. Each is taken from the list once.", "O(n)", "The list of words is a copy of the question."),
        draw.remember(
            "**Functions can be values in a dictionary.** That replaces a chain of `if`.",
            "**Try `int(word)`, and catch the `ValueError`,** to find out whether a word is a number.",
            "**`pop()` from the end is quick,** `pop(0)` from the front is slow. So reverse the list once.",
        ),
    ]
