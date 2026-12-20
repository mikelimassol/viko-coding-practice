## Idea

The list is sorted, so one look at the middle rules out half of it. Repeat this with the half that is left until the value is found or nothing remains.

## How the code works

1. `low` and `high` are the first and last positions where the value could still be.
2. `middle` is halfway between them.
3. If the middle value is too large, the search goes on to the left of it. If it is too small, to the right.
4. If it is equal, its position is returned.
5. When `low` passes `high`, no position is left, and a `ValueError` is raised.

## Why it is correct

If the value is in the list, it is always between `low` and `high`. This is true at the start, and each step only drops positions that can't hold it, because the list is sorted. The range gets smaller every time, as `middle` itself is excluded, so the loop must end.

## Complexity

- **Time:** O(log n). A million items need about 20 steps.
- **Space:** O(1).

## Edge cases and easy mistakes

- **`low <= high`**, not `<`: with `<`, a range with a single item is never checked.
- **`middle - 1` and `middle + 1`:** moving to `middle` itself can loop forever.
- **An empty list** starts with `high = -1`, so the loop doesn't run and the error is raised.
- If the value appears several times, any of its positions may be returned.

## Other approaches

- **`bisect_left`** from the standard library finds the first possible position. Check that it is inside the list and holds the value. Best in real code, and it also handles repeated values.
- **Recursion** on slices looks neat, but copying the slices makes it O(n).
- **`list.index`** is O(n), and the better choice for a list that isn't sorted.
