def dry_run(input_data):
    def picture(lines):
        # The solution empties the list it gets, so give it copies.
        result, steps = trace(lambda: evaluate(list(lines)), "word = input_data.pop(0).lower()", "return stack")
        figures = []
        for now, after in zip(steps, steps[1:]):
            word = now.input_data[0].lower()
            if is_integer(word):
                why = "a number, so put it on top"
            elif word in now.defines:
                why = f"our own word, so read {' '.join(now.defines[word])} instead"
            elif word in "+-*/":
                why = "take the top two numbers, and put the result back"
            else:
                why = {"dup": "copy the top number", "drop": "throw the top number away", "swap": "swap the top two", "over": "copy the second number to the top"}[word]
            stack = after.stack
            figures.append(draw.row(f"{word}: {why}", draw.cells(stack, "blue", {len(stack) - 1: "top"} if stack else None, green=[len(stack) - 1])))
        return result, figures

    answer, figures = picture(input_data)
    own = [": double 2 * ;", "3 4 + double dup -"]
    own_answer, own_figures = picture(own)
    return answer, [
        draw.idea(
            "Forth is a small language that works on a **stack**: a pile of numbers. You put things on top, and you take things from the top. A Python list does that with `append` and `pop`.",
            "Numbers go onto the pile. A word such as `+` takes its numbers from the pile and puts the result back. So `3 4 +` means 3 + 4, and no brackets are ever needed.",
        ),
        draw.section(
            "1. Learn the new words",
            draw.text("A line such as `: double 2 * ;` defines a word: *double* means `2 *`. " + ("There are none in this sample." if len(input_data) == 1 else "")),
            draw.text("If the definition uses words that were defined earlier, they are replaced at once. So a later change of those words doesn't matter."),
            code=draw.block("while input_data[0][:1] == ':':"),
        ),
        draw.section(
            "2. Read the words from left to right",
            *figures,
            draw.code(f"return {answer}"),
            draw.text(f"This sample only has numbers. Here is a program of our own: `{own[0]}` and then `{own[1]}`"),
            *own_figures,
            draw.legend(green="Top of the stack", blue="The rest of the stack"),
            code=draw.block("if is_integer(word):\n".strip(), "input_data = defines[word] + input_data") + "\n" + draw.block("elif word == '+':", "stack.append(stack.pop() + stack.pop())"),
        ),
        draw.section(
            "3. When there is not enough on the stack",
            draw.text("`pop` on an empty list raises an `IndexError`. The solution turns it into its own `StackUnderflowError`, which says what went wrong in the words of the task."),
        ),
        draw.cost("O(n²)", "`n` is the number of words. Each is one step on the stack, but `pop(0)` moves all the other words up by one. With a `deque`, it would be `O(n)`.", "O(n)", "The stack and the list of words."),
        draw.remember(
            "**A stack: `append` to put on top, `pop` to take from the top.**",
            "**Order matters for - and /:** the number on top is the *second* one of the calculation.",
            "**Translate errors** into ones that make sense for the task.",
        ),
    ]
