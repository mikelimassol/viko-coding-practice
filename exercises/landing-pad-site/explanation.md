## Idea

For each spot, find the largest free square that has its bottom right corner there. It depends on only three neighbours: the spot above, the one on the left, and the one diagonally between them.

## How the code works

1. `above` holds the side lengths for the row above, with an extra 0 for the left edge.
2. A spot that isn't free gets 0.
3. A free spot gets 1 plus the smallest of its three neighbours.
4. If the side is larger than ever before, the top left corner is worked out from the bottom right one and stored.

## Why it is correct

A square with side `s` at a spot contains three squares with side `s - 1`, which end above, to the left and diagonally. So `s - 1` can't be larger than any of the three. The other way round, if all three have at least that side, together with the free spot they cover the whole larger square. So the smallest of them decides.

Among squares of the same size, the order of the bottom right corners is the same as that of the top left ones. So the first one found is the one that is wanted.

## Complexity

- **Time:** O(rows · columns).
- **Space:** O(columns).

## Edge cases and easy mistakes

- **Only a larger side** replaces the best, so `>` and not `>=`.
- **The answer is the top left corner:** subtract `side - 1`, not `side`.
- **No free spot:** the result stays `None`.
- **The shifted index:** `above[right]` is the diagonal one, and `above[right + 1]` the one directly above.

## Other approaches

- **Sums of rectangles:** with running totals in both directions, each square can be checked in O(1). With a binary search for the side, that is O(rows · columns · log).
- **Grow a square at each spot:** O(rows · columns · side²), simple, but slow on an empty roof.
- **A full table** instead of two rows: easier to explain, with more space.
