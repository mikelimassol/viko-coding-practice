A small café writes down, at the end of each day, how much its bank balance went up or down. The accountant keeps asking about different periods: "How much did we gain or lose from day 3 to day 40?"

## Your task

`changes` holds the change for each day, where the first entry is **day 1**. Each period is `[first, last]`. Return the **net change** over each period, in the order of `periods`.

- Both the first and the last day of a period count.
- A period may go past the last day in the book. Days without an entry change nothing.
