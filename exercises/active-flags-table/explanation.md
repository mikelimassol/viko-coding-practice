## Idea

Build the loads of all the settings by doubling: each new flag copies the table and adds its load to the copy. Then store running totals, so that the sum over any range is one subtraction.

## How the code works

1. `table` starts with setting 0, which has a load of 0.
2. For each flag, the settings with this flag on are the same as all the settings so far, plus its load. They are added at the end, in the right order.
3. `before[n]` is the total load of the settings 0 to `n - 1`.
4. A range is `before[last + 1] - before[first]`.

## Why it is correct

After `i` flags, the table holds the settings 0 to `2^i - 1`. Flag `i` adds `2^i` to the number of a setting, so the setting `2^i + s` has the same other flags as `s`. Its load is `table[s] + loads[i]`, and it stands exactly `2^i` places further on.

The total up to `last` minus the total before `first` leaves the settings in the range.

## Complexity

- **Time:** O(2^f + r) for f flags and r ranges. Every setting takes one addition.
- **Space:** O(2^f) for the two lists.

## Edge cases and easy mistakes

- **Both ends count**, so it is `before[last + 1]`, and the extra 0 at the start is needed.
- **No flags:** there is only setting 0.
- The comprehension is finished before `+=` adds anything, so the table doesn't grow while it is being read.

## Other approaches

- **From the lowest flag that is on:** `table[s] = table[s & (s - 1)] + load` of that flag. The same number of steps, one setting at a time.
- **Add up the flags of every setting:** O(f · 2^f). A little slower, and simple.
- **Count per flag without a table:** work out how often flag `i` is on in the settings before `n`. That is O(f) for each range and needs no table, so it also works for many flags.
