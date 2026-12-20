## Idea

The list is sorted, so the cheapest and the dearest remaining items tell you a lot. If their total is too high, the dear one can't be used with anything. If it fits, the cheap one has found its best partner. Either way, one item is finished after each look.

## How the code works

1. `low` starts at the cheapest item and `high` at the dearest.
2. If the total is over the budget, move `high` down.
3. Otherwise the pair fits. Store it if its total is strictly higher than the best so far, then move `low` up to try for more.
4. Stop when the pointers meet, because the two items must be different.

## Why it is correct

When the total is too high, `prices[high]` was paired with the cheapest item left. Every other partner costs at least as much, so it can be dropped. When the total fits, `prices[low]` was paired with the dearest item that could still be possible, so no other partner gives it a higher total. Each step removes an item only after its best pair has been seen, so the best pair can't be missed.

`low` only moves up, so for equal totals the pair with the cheapest item comes first. Only a strictly higher total replaces it.

## Complexity

- **Time:** O(n). Each step moves one pointer, and they can only move towards each other.
- **Space:** O(1).

## Edge cases and easy mistakes

- **No pair fits**, or there are fewer than two items: `best` stays an empty list.
- **Ties:** with `>=` instead of `>`, a later pair with a dearer first item would win.
- **Equal prices** are fine as two items. Using `low <= high` would pair an item with itself.
- A total that is exactly the budget is allowed.

## Other approaches

- **Binary search:** for each item, search for the dearest partner that still fits. This is O(n log n) and also easy to get right.
- **All pairs:** O(n²), too slow for a long price list.
- **A set of seen prices** finds an exact total in O(n), but not the closest total below a limit. It is the better tool when the list isn't sorted and the total must match exactly.
