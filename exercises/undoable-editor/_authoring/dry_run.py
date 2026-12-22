def dry_run(script):
    answer, figures = [], []

    def edits(items):
        return [f"{'type' if typing else 'delete'} {text!r}" for typing, text in items]

    for step in play(script, answer):
        editor = step.names["editor"]
        call = step.line.removeprefix("editor.").removeprefix("editor = ")
        if call.startswith("type"):
            why = "add the letters. Note the edit in done, and forget everything in undone"
        elif call.startswith("delete"):
            why = "take the letters off the end, and note which ones they were"
        elif call.startswith("undo"):
            why = "do the opposite of the last edit, and move it to undone"
        elif call.startswith("redo"):
            why = "do the edit again, and move it back to done" if step.value else "nothing to redo, because typing cleared the list"
        elif call.startswith("text"):
            why = "join the letters"
        else:
            why = "an empty editor"
        figures.append(draw.text(f"`{call}`: {why}"))
        figures.append(draw.row("The text", draw.cells(editor._characters, "green")))
        figures.append(draw.table(["done", "undone"], [[", ".join(edits(editor._done)) or "empty", ", ".join(edits(editor._undone)) or "empty"]]))
    return answer, [
        draw.idea(
            "To undo, we have to know what was done. Keeping a copy of the whole text for each step would need a lot of memory. It is enough to keep the **edits**: what was typed or deleted.",
            "Every edit has an exact opposite: undo typing by deleting, and undo deleting by typing the same letters again. That is why a deletion remembers its letters.",
            "There are two **stacks**. `done` holds the edits to undo, the latest on top. `undone` holds the edits to redo.",
        ),
        draw.section(
            "1. Every edit goes through the same door",
            *figures,
            code=draw.block("def _edit(self, is_typing, text):"),
        ),
        draw.section(
            "2. Undo is the opposite edit",
            draw.text("`not is_typing` turns the edit around. A new edit clears `undone`, because after it the old future no longer fits."),
            draw.code(f"editor.text() = {answer[-1]!r}"),
            code=draw.block("def undo(self):") + "\n...\n" + draw.block("def _apply(self, is_typing, text):"),
        ),
        draw.cost("O(k)", "`k` is the number of letters in the edit. The length of the whole text doesn't matter, except for `text()`, which joins all n letters.", "O(n)", "`n` counts the text and all the letters ever typed or deleted."),
        draw.remember(
            "**Undo and redo: two stacks.** An edit moves from one to the other.",
            "**Store the change, not the whole text.**",
            "**A new edit clears the redo list.**",
        ),
    ]
