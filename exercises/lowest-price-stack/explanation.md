## Idea

The cheapest painting only changes when something is added or taken from the top. So store, with every painting, the cheapest one from the bottom up to it. The answer for the whole pile is then always stored at the top.

## How the code works

1. Each entry is `(name, cheapest)`, where `cheapest` is a `(price, name)` pair.
2. `add` compares the new price with the cheapest one below. The older painting stays the cheapest only if it costs strictly less.
3. `take` removes the top entry. The entry below already knows the cheapest painting of what is left.
4. `cheapest` reads the stored answer from the top without removing anything.

## Why it is correct

The paintings below an entry can't change while the entry is in the pile. So what was true when it was added is still true when it is on top again. Each stored answer is the better of the new painting and the answer below, which is the cheapest of the whole pile up to there.

## Complexity

- **Time:** O(1) for each method.
- **Space:** O(n), with one extra pair per painting.

## Edge cases and easy mistakes

- **Ties:** the painting nearest the top wins, so an equal price replaces the stored one. With `<=` the older one would be returned.
- **An empty pile** returns `None` from both `take` and `cheapest`.
- Keeping only **one** variable for the cheapest fails as soon as that painting is taken: there is no quick way to find the next cheapest.
- Paintings may share a name, so compare prices, and don't look anything up by name.

## Other approaches

- **A second stack** that only holds new lowest prices saves space when they are rare. Remove from it when that painting is taken. With equal prices you must push again, or it goes out of step.
- **A heap** finds the cheapest quickly, but `take` removes by position, so old entries have to be skipped later. O(log n), and more complicated.
- **Search the pile** for each question: O(n), which is what the exercise rules out.
