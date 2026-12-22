def dry_run(input_string):
    def picture(text):
        result, steps = trace(lambda: is_paired(text), "if char in counterparts.values():", "return False", "return not stack")
        pairs = {")": "(", "}": "{", "]": "["}
        figures = []
        at = -1
        for now in steps:
            if now.line.startswith("if"):
                at += 1
                if now.char in pairs.values():
                    why, tone, stack = "opens, so put it on the stack", "blue", [*now.stack, now.char]
                elif now.char in pairs:
                    top = now.stack[-1] if now.stack else None
                    good = top == pairs[now.char]
                    why = f"closes, and {top} is on top: they match, so take it off" if good else f"closes, but {top} is on top: they don't match" if top else "closes, but nothing is open"
                    tone, stack = ("green" if good else "red"), now.stack[:-1]
                else:
                    why, tone, stack = "is not a bracket, so skip it", "grey", now.stack
                figures.append(draw.row(f"{now.char} {why}", draw.cells(text, "grey", **{tone: [at]}), result=f"stack: {' '.join(stack) or 'empty'}"))
        return result, figures

    answer, figures = picture(input_string)
    own = "{[a](]}"
    own_answer, own_figures = picture(own)
    return answer, [
        draw.idea(
            "Brackets close in the opposite order: the one opened **last** must be closed **first**. That is exactly what a **stack** does: you take off what you put on last.",
            "So put every opening bracket on the stack. For a closing one, the top of the stack must be its partner.",
        ),
        draw.section(
            "1. Read from left to right",
            *(figures or [draw.text("The text is empty, so there is nothing to read. The stack stays empty.")]),
            draw.text(f"A longer example of our own, `{own}`:"),
            *own_figures,
            draw.legend(blue="Opens", green="Closes the right one", red="Wrong: stop", grey="Other"),
            draw.text("`counterparts` maps each closing bracket to its opening one."),
            code=draw.block("for char in input_string:"),
        ),
        draw.section(
            "2. Is anything still open?",
            draw.text("`not stack` is true if the stack is empty. In a text such as `((`, nothing goes wrong on the way, but two brackets are left at the end."),
            draw.code(f"return {answer}"),
            code="return not stack",
        ),
        draw.cost("O(n)", "`n` is the length of the text. Each character is put on the stack and taken off at most once.", "O(n)", "If all the brackets are opening ones, all of them are on the stack."),
        draw.remember(
            "**Last opened, first closed → stack.**",
            "**Three ways to fail:** the wrong partner, a closing bracket with nothing open, and something left open at the end.",
        ),
    ]
