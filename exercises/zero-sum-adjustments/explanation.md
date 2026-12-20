## Idea

Sort the amounts. Then fix the smallest amount of the group, and look for two others that add up to its opposite. In a sorted list, two pointers find those pairs in a single pass. Sorting also puts equal amounts next to each other, so repeats are easy to skip.

## How the code works

1. Sort a copy of the amounts.
2. For each `first`, stop if it is positive: three positive amounts can't add up to 0.
3. Skip `first` if it equals the amount before it, because its groups have already been found.
4. `low` starts right after `first`, and `high` at the end. If the total is too high, move `high` down. If it is too low, move `low` up.
5. If the total is 0, store the group, and move `low` past all equal amounts.

## Why it is correct

For a fixed `first`, a total above 0 means `amounts[high]` is too large even with the smallest partner left, so it can be dropped. The same holds the other way round for `low`. So no valid pair is skipped.

Each group is found once: `first` is taken only at its first position, and after a match `low` moves to a new value, which makes the third amount new as well. The groups come out in ascending order, because `first` and `low` only move up.

## Complexity

- **Time:** O(n²): sorting takes O(n log n), and each of the n first amounts needs one O(n) pass.
- **Space:** O(n) for the sorted copy, besides the result.

## Edge cases and easy mistakes

- **Three zeros** form a valid group. Stopping at `first >= 0` would miss it, so the check is `first > 0`.
- **Using an amount twice** is allowed only if it is in the list twice. `low` starts after `first`, so this works by itself.
- Compare `first` with the amount **before** it. Comparing with the next one would lose groups such as `[-2, -2, 4]`.
- Skipping repeats on the `high` side isn't needed: once `low` changes, the old `high` value no longer fits.

## Other approaches

- **A set for each first amount:** store the amounts seen so far and look up the missing one. Also O(n²), but it needs more space, and the repeats and the order need extra work.
- **All groups of three:** O(n³), too slow from a few hundred amounts on.
- The same pattern extends to four amounts: fix two, then use two pointers, for O(n³).
