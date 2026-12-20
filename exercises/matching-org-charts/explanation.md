## Idea

Walk through both charts at the same time, always at the same position in both. At each position, there are only a few cases: both are empty, one is empty, or both have a person.

## How the code works

1. If both are empty, nothing is different.
2. If only `old` is empty, this position doesn't match. The people below in `new` don't match either, and are counted by the same function.
3. If only `new` is empty, the two are swapped, and the case before applies.
4. If both have a person, add 1 if the jobs differ, and go on with the left and the right sides.

## Why it is correct

Both charts are followed in step, so the two nodes are always at the same position. Every position that exists in at least one of them is visited once, and adds 1 exactly when it doesn't match. Positions that exist in neither end the walk.

## Complexity

- **Time:** O(n) for n positions in both charts together.
- **Space:** O(d) for the deeper chart.

## Edge cases and easy mistakes

- **Don't stop at a difference:** positions below it may still match, or differ as well.
- **A missing part** counts with all its people, not just once.
- **`True` counts as 1**, so `(old.val != new.val)` can be added directly. The brackets are needed.
- **The same people on the other side** don't match, because the position counts.

## Other approaches

- **A stack or queue of pairs:** no recursion, and safe for very deep charts.
- **A dictionary from position to job** for each chart: number the positions as `2i` and `2i + 1`, and compare. Simple, but the numbers get huge in deep charts.
- **One shorter function** that treats an empty side as a node without children saves the swapped case.
