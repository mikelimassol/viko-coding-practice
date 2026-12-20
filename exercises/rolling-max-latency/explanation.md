## Idea

A reading is useless once a newer one is at least as high: the newer one lasts longer and is never beaten by the older. Throw such readings away, and the rest are ordered from highest to lowest. The answer is always at the front. This structure is called a monotonic deque.

## How the code works

1. `candidates` holds `(second, latency)` pairs, oldest first, with falling latencies.
2. For a new reading, remove from the back every candidate that is not higher.
3. Add the new reading at the back.
4. Remove candidates from the front that are `window` seconds old or more.
5. The front is now the highest latency in the window, so store it.

## Why it is correct

A removed candidate can never be the answer again. If it was removed from the back, a reading that is newer and at least as high covers every window it could still be in. If it was removed from the front, it is too old, and it only gets older.

What remains is sorted from high to low, so the first candidate is the maximum. The new reading itself always stays, so the deque is never empty.

## Complexity

- **Time:** O(n). Each reading is added once and removed at most once, so the inner loops take O(n) steps in total.
- **Space:** O(n) in the worst case, when the latencies keep falling within one window.

## Edge cases and easy mistakes

- **Exactly `window` seconds old** is too old, so the check is `>=`.
- Readings come at irregular times, so the window is measured in seconds, not in the number of readings. Several readings may expire at once, which is why this is a `while` and not an `if`.
- **Equal latencies:** removing the older one is safe, because the newer one lasts longer.
- Use a `deque`: `list.pop(0)` moves the whole list each time.

## Other approaches

- **Heap:** store `(-latency, second)` and remove the top while it is too old. O(n log n), and often the first idea that comes to mind.
- **Search the window for each reading:** O(n · w) for w readings in the window, too slow when the window is large.
