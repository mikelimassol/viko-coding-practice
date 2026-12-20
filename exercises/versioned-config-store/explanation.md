## Idea

Never overwrite a setting. Add each change to the end of that setting's own history instead. Changes arrive in order of time, so every history is already sorted, and a binary search finds the value at any moment.

## How the code works

1. For each key there are two lists of the same length: the times of the changes, and the values from then on.
2. `set` adds to the end of both.
3. `delete` is stored as a change to `None`.
4. `get` uses `bisect_right` to count the changes up to and including the time. The last of them holds the value. If there are none, the setting didn't exist yet.

## Why it is correct

The value at a given second is the one from the latest change that isn't later. As the times are sorted, all such changes are at the start of the list, and the last of them is at position `count - 1`. Changes with the same time are stored in the order in which they arrived, so the last one counts, as it should.

## Complexity

- **Time:** O(1) for `set` and `delete`, and O(log n) for `get`, with n changes to the key.
- **Space:** O(n) for all the changes.

## Edge cases and easy mistakes

- **The same time:** `bisect_right` goes past all equal times. `bisect_left` would miss a change made at exactly that second.
- **A question before the first change:** `count` is 0. Without the check, `values[-1]` would return the **latest** value.
- **An unknown key:** `get(key, [])` gives an empty list, and nothing is added to the store by looking.
- Deleting a setting that doesn't exist adds a harmless `None`.
- A value such as `0` or `""` is a real value, so test the count and not the value.

## Other approaches

- **One list of `(time, value)` pairs** with `bisect_right(..., key=...)` avoids keeping two lists in step. Comparing the pairs directly would fail when values can't be compared.
- **A full copy of all settings for each change** answers quickly, but uses far too much memory.
- If changes could arrive out of order, `insort` keeps the list sorted, at O(n) for each insert.
