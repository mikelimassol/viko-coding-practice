"""Slow but obviously correct. It must time out on the large cases."""


class UndoableEditor:
    def __init__(self):
        self._edits = []
        self._active = 0

    def type(self, text):
        self._edit(("type", text))

    def delete(self, count):
        self._edit(("delete", count))

    def undo(self):
        if self._active == 0:
            return False
        self._active -= 1
        return True

    def redo(self):
        if self._active == len(self._edits):
            return False
        self._active += 1
        return True

    def text(self):
        return self._replay(self._edits[: self._active])

    def _edit(self, edit):
        edits = [*self._edits[: self._active], edit]
        if self._replay(edits) != self.text():
            self._edits = edits
            self._active += 1

    def _replay(self, edits):
        text = ""
        for kind, value in edits:
            if kind == "type":
                text += value
            else:
                text = text[: max(len(text) - value, 0)]
        return text
