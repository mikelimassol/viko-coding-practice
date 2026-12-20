## Idea

Cut both lists so that the readings left of the two cuts are exactly those that come before the median. Choosing how many come from `first` fixes how many come from `second`. The right number can be found with a binary search, without merging anything.

## How the code works

1. `before = (a + b) // 2` readings come before the median.
2. `low` is the number of them taken from `first`. It starts at what is needed even if all `b` readings of `second` are used, and can't exceed `a` or `before`.
3. In the search, `middle` means "take `middle` from `first` and `before - middle` from `second`". If the next reading of `first` is smaller than the last one taken from `second`, more must come from `first`.
4. After the search, the median is the smaller of the two readings that follow the cuts.

## Why it is correct

A cut is right when every reading to its left is at most as high as every reading to its right. Both lists are sorted, so only the readings directly next to the cuts matter.

As more are taken from `first`, its next reading never falls, and the last one taken from `second` never rises. So the condition in step 3 is true up to some point and false from then on, which is what a binary search needs. With exactly `before` readings on the left, the smallest one on the right is the median.

## Complexity

- **Time:** O(log(min(a, b))) for each moment, because the range from `low` to `high` is at most as long as the shorter part.
- **Space:** O(1) besides the result.

## Edge cases and easy mistakes

- **The starting range** keeps both positions valid. Without it, `second[before - middle - 1]` could be outside the list.
- **One bridge has no readings yet:** the range has a single value, and the median comes from the other bridge.
- **An even number of readings** needs the higher of the two in the middle. `before = (a + b) // 2` gives exactly that.
- Only the first `a` and `b` readings count, hence the checks `low < a` and `before - low < b`.

## Other approaches

- **Merge up to the middle:** O(a + b) for each moment. Simple, and fine for a single question.
- **Find the k-th smallest by dropping k/2 readings at a time:** also logarithmic, and some find it easier to remember.
- **Two heaps** suit readings that arrive one by one, but not moments in any order.
