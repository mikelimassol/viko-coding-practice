## Idea

All three answers come from the same list: the last score, the highest score, and the three highest. Python has a tool for each, so the class only has to name them.

## How the code works

1. The constructor keeps the list of scores.
2. `latest` returns the last entry.
3. `personal_best` returns the maximum.
4. `personal_top_three` sorts a copy from high to low and cuts off everything after the third.

## Why it is correct

The scores are in the order in which they were played, so the latest is at the end. After sorting from high to low, the best three are at the start. A slice never fails when the list is too short, so fewer than three scores just give a shorter list.

## Complexity

- **Time:** O(1) for `latest`, O(n) for `personal_best`, and O(n log n) for `personal_top_three`.
- **Space:** O(n) for the sorted copy.

## Edge cases and easy mistakes

- **`scores.sort()` changes the list itself.** After that, `latest` would return the wrong score. `sorted` makes a copy, so use that.
- **Fewer than three scores:** return what there is.
- **Equal scores** each count, so don't use a set.
- The class keeps the caller's list, not a copy. If the caller adds a score, it shows up here too.

## Other approaches

- **`heapq.nlargest(3, scores)`** finds the top three in O(n), because it only keeps three candidates. Better for very long lists.
- **Keep the top three up to date** while scores arrive. This helps when scores are added all the time.
