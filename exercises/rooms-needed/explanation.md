## Idea

You don't need to know which meeting is in which room. Only the moments count at which the number of rooms in use changes: plus one at a start, minus one at an end. Go through them in order and remember the highest number.

## How the code works

1. Every meeting gives two changes: `(start, 1)` and `(end, -1)`.
2. Sort them. At the same minute, `-1` comes before `1`.
3. Add up the changes. When the number is higher than ever before, store it with its time.

## Why it is correct

After all the changes up to some minute, `in_use` is the number of meetings that have started and not ended. That many rooms are needed then, and they are also enough: a meeting that starts can always take any room that is free. So the answer is the highest value. It is stored only when it is exceeded, so the time is the earliest.

## Complexity

- **Time:** O(n log n) for sorting the 2n changes.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A meeting that starts when another ends** can take over the room. The ends must be handled first, and the `-1` takes care of that by itself.
- **No meetings** give `[0, 0]`.
- **The highest value is only reached at a start**, so it is enough to look after each change.
- `>=` instead of `>` would return the latest time.

## Other approaches

- **A heap with the ends of the running meetings:** sort by start, and reuse the room that becomes free first. Also O(n log n), and better if every meeting has to be given a room.
- **Sort starts and ends separately** and walk along both with two pointers. The same idea without pairs.
- **A counter for each minute:** add up over the day. Good when the times are small numbers.
