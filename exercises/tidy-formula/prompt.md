People type formulas into a spreadsheet, and often there is a round bracket too many. The spreadsheet repairs such a formula by itself, and takes out only what is wrong.

## Your task

A `)` always closes the **nearest** `(` before it that is still open. Remove from `formula`:

- every `)` that has no open `(` left to close;
- every `(` that is never closed.

Return the formula without them. Everything else stays as it is, spaces included.

- Whatever is between two double quotes `"` is text. **Brackets in a text** don't open or close anything, and they always stay.
- The first `"` starts a text, the next one ends it, and so on.
- Only round brackets matter. `[` and `{` are characters like any other.
