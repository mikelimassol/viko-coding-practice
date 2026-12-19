You are building the text box of a note-taking app. People type and delete at the end of the text, and they expect undo and redo to behave the way they do everywhere else.

## Your task

Write the class `UndoableEditor`. It starts with an empty text.

| Method | What it does |
|---|---|
| `type(text)` | Adds `text` to the end |
| `delete(count)` | Removes the last `count` characters, or everything if there are fewer |
| `undo()` | Reverses the latest edit that is still in effect. Returns `True`, or `False` if there is nothing to undo |
| `redo()` | Repeats the edit that was undone last. Returns `True`, or `False` if there is nothing to redo |
| `text()` | Returns the current text |

- Each call of `type` or `delete` is one edit, however many characters it changes.
- A new edit throws away everything that could still be redone.
- A call that **changes nothing**, such as typing an empty text or deleting from an empty one, is **not an edit**. It can't be undone, and it leaves what can be redone alone.
