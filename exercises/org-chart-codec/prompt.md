Two offices want to exchange their organisation charts by e-mail. One office turns a chart into a text, and the other office turns that text into the same chart again. In these charts, every manager has at most two people reporting directly to them, one on the left and one on the right.

## Your task

Write the class `OrgChartCodec`. You choose what the text looks like.

| Method | What it does |
|---|---|
| `encode(boss)` | Returns a **string** that describes the whole chart. `boss` is its top node, and the value of each node is a name |
| `decode(text)` | Returns the top node of a new chart, with the same names in the same places |

- A name can contain **any characters**: spaces, commas, digits, brackets, quotes and even line breaks. It can also be empty, which is not the same as a missing person.
- Several people may have the same name.
- An empty chart is `None`.
- The text must hold everything, because `decode` runs on **another computer**. A different codec object may do the decoding.
