## Idea

Store the edits, not the texts. Each edit can be reversed: typing is undone by deleting the same characters, and deleting by typing them again. Two stacks hold what can be undone and what can be redone.

## How the code works

1. The text is a list of characters, so adding and removing at the end is cheap.
2. `type` and `delete` both go to `_edit`, with the affected text. `delete` first works out which characters disappear.
3. `_edit` ignores empty changes. Otherwise it applies the edit, stores it on `_done` and clears `_undone`.
4. `undo` takes the latest edit, applies the opposite, and moves it to `_undone`. `redo` does the reverse.
5. `_apply` is the only place that changes the text.

## Why it is correct

Edits are always undone in the opposite order to how they were made. So when an edit is undone, the text is just as it was right after that edit, and the reverse operation fits exactly. The same is true for redo. A new edit leads to a different text, in which the old redo steps would make no sense, so they are cleared.

## Complexity

- **Time:** O(k) for an edit, undo or redo of k characters. `text()` is O(n), because it joins the characters.
- **Space:** O(n) for the text, plus everything that was ever typed or deleted.

## Edge cases and easy mistakes

- **Deleting more than there is** removes everything. `max(..., 0)` stops the slice from starting at a negative position, which would count from the end.
- **Edits that change nothing** aren't stored, and must not clear the redo steps.
- `del characters[-0:]` would delete **everything**. The check for empty text prevents that.
- A deletion has to store the deleted characters. The count alone can't bring them back.

## Other approaches

- **A copy of the text for every edit:** very simple, but the memory grows with the number of edits times the length of the text.
- **One list of edits and a position:** undo moves the position back, redo moves it forward, and a new edit cuts off the rest. It is equivalent to the two stacks.
- **Command objects** with `apply` and `reverse` methods suit an editor with many kinds of edits.
