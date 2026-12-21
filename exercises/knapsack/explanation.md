## Idea

Each item is either taken or not. If it is taken, the rest of the knapsack has to be filled as well as possible with the other items. So solve the task for every smaller weight limit and every number of items, and store the results.

## How the code works

1. `totals[w][i]` is the highest value with a limit of `w` and the first `i` items.
2. If item `i` is too heavy, the value is the same as without it.
3. Otherwise two values are compared: without it, and with it. With it means its own value plus the best for the weight that is left and the items before.
4. The result is the entry for the full limit and all the items.

## Why it is correct

In a best packing, the last item is either in or out. If it is out, the packing is a best one for the items before. If it is in, the rest must be a best packing for the weight that is left. Both values are in the table already, so the larger one is right.

## Complexity

- **Time:** O(w · n) for a limit w and n items.
- **Space:** O(w · n).

## Edge cases and easy mistakes

- **Taking the items with the best value per weight** isn't always right, because items can't be cut.
- **`index - 1`** in both cases makes sure that each item is used once at most.
- **No items, or a limit of 0:** the table only has zeros.
- **All items too heavy:** the result is 0.

## Other approaches

- **One row is enough:** go through the items, and update the limits **from high to low**. From low to high, an item could be used several times. O(w) space, and the version that interviewers like to see.
- **Recursion with `cache`** over the item and the remaining weight: the easiest to write.
- **All choices of items:** O(2^n). Good for very few items and a huge limit, where the table would be too large.
