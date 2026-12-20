## Idea

The widest board with a given height ends where a lower building appears. Keep a stack of boards that can still grow to the right, with rising heights. When a lower building comes, the boards that are too high are finished, and their areas are known.

## How the code works

1. Each entry of `growing` is `(first building, height)`.
2. A 0 is added at the end, so that every board gets finished.
3. For each building, remove all boards that are at least as high. Each of them covers the buildings from its first one up to the one before this.
4. Rank a finished board by its area, then its width, and keep the best.
5. Push a board with the height of this building. It starts where the **last removed** board started, because all of those buildings were at least as high.

## Why it is correct

The best board is exactly as high as the lowest building it covers, or it could be raised. For that height, its left end is just after the last lower building, and its right end just before the next lower one. The stack finds exactly this range for each height: an entry keeps the furthest possible start, and is removed at the first building that is too low.

Removing at equal heights is fine, because the new entry takes over the start and grows on.

## Complexity

- **Time:** O(n). Each building is pushed and removed once.
- **Space:** O(n), for a street whose buildings keep rising.

## Edge cases and easy mistakes

- **The 0 at the end** matters: without it, boards that reach the last building are never counted.
- **Ties:** the rank `(area, width)` prefers the wider board. Boards with the same area and width are finished from left to right, and only a better rank replaces the best, so the leftmost wins.
- **All heights 0**, or no buildings, gives `None`, because boards of height 0 are skipped.
- `last` is `position - 1`: the current building is the first one that isn't covered.

## Other approaches

- **Two passes:** find the next lower building on each side for every building, then work out all the areas. Also O(n), and easier to explain, with more arrays.
- **Widen from each building** in both directions: O(n²) for equal heights.
- **Divide at the lowest building:** the best board covers everything at that height, or lies fully on one side. O(n log n) with a fast way to find the lowest, O(n²) without.
