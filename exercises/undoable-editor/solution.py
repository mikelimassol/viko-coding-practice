# Time O(k) for an edit, undo or redo of k characters, O(n) for text().
# Space O(n) for the text and everything typed or deleted.
class UndoableEditor:
    def __init__(self):
        self._characters = []
        # Edits as (is_typing, text), the latest one last.
        self._done = []
        self._undone = []

    def type(self, text):
        self._edit(True, text)

    def delete(self, count):
        kept = max(len(self._characters) - count, 0)
        self._edit(False, "".join(self._characters[kept:]))

    def undo(self):
        if not self._done:
            return False
        is_typing, text = self._done.pop()
        self._apply(not is_typing, text)
        self._undone.append((is_typing, text))
        return True

    def redo(self):
        if not self._undone:
            return False
        is_typing, text = self._undone.pop()
        self._apply(is_typing, text)
        self._done.append((is_typing, text))
        return True

    def text(self):
        return "".join(self._characters)

    def _edit(self, is_typing, text):
        if not text:
            return
        self._apply(is_typing, text)
        self._done.append((is_typing, text))
        self._undone.clear()

    def _apply(self, is_typing, text):
        if is_typing:
            self._characters.extend(text)
        else:
            del self._characters[-len(text) :]
