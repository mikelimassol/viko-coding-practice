## Idea

The windows are sorted, so each one falls into one of three groups: completely before the new window, completely after it, or close enough to be merged. Merge the middle group into one window, and put the three parts together.

## How the code works

1. `start` and `end` begin as the new window.
2. A window that ends at least `gap` minutes before `start` goes into `before`.
3. A window that starts at least `gap` minutes after `end` goes into `after`.
4. Any other is merged: `start` becomes the smaller start, and `end` the larger end.
5. The result is `before`, the merged window and `after`.

## Why it is correct

The old windows are at least `gap` apart. So when the merged window grows to the left, it reaches the start of a window whose neighbour before it is still far enough away, and that one was rightly put into `before`. Growing to the right may bring in the next window. As the windows are visited in order, that one is checked against the new `end`.

## Complexity

- **Time:** O(n), because the list is already sorted.
- **Space:** O(n) for the result.

## Edge cases and easy mistakes

- **A break of exactly `gap` minutes** is enough, so the comparison is `>=`.
- **A gap of 0:** windows that touch stay apart, and only real overlaps are merged.
- **No windows yet:** the result is the new one alone.
- **The new window may lie completely inside an old one.** `min` and `max` handle that, while `end = window[1]` would not.
- The caller's lists aren't changed.

## Other approaches

- **Add it, sort, and merge everything:** O(n log n), and it reuses the well-known merging of intervals. A good first answer.
- **Binary search** for the first and last window that are merged: O(log n) to find them, but building the new list is O(n) anyway.
