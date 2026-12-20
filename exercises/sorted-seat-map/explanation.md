## Idea

In each row, the seats a customer can afford are the ones on the left, up to some point. The next row is at least as dear in every column, so that point can only move left. Find it with a binary search in each row, inside the limit from the row before.

## How the code works

1. For each customer, `affordable` starts at the full width of a row.
2. `bisect_right` finds how many seats in the row cost at most the budget, looking only at the first `affordable` ones.
3. That number is added to `seats`, and is the limit for the next row.
4. If it is 0, no later row has an affordable seat either, so the loop stops.

## Why it is correct

Each row is sorted, so `bisect_right` counts the seats with a price up to the budget, equal prices included. A seat that is too dear in one row has seats below it that cost at least as much. So cutting the search at `affordable` never leaves out a seat that would count.

## Complexity

- **Time:** O(r log s) for a customer who accepts r rows of s seats, and less when the limit shrinks quickly.
- **Space:** O(1) besides the result.

## Edge cases and easy mistakes

- **A price equal to the budget** counts, so `bisect_right` is right and `bisect_left` is wrong.
- **`rows` limits the rows** to the first ones, even if later rows have affordable seats.
- `prices[:rows]` copies only the list of rows, not the seats.
- The whole map isn't one sorted list: the first seat of a row may be cheaper than the last one of the row before. So a single binary search over everything doesn't work.

## Other approaches

- **Staircase walk:** start at the right end of the first row, go left while the price is too high, and down otherwise. O(r + s) per customer. This is better for square maps, while the binary search is better for few, very long rows.
- **Sort all the prices** to answer budgets quickly. The row limit of each customer spoils this, unless the customers are handled in order of `rows`.
- **Look at every seat:** O(r · s) for each customer.
