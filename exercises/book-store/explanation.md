## Idea

Only how often each volume appears matters. Pick a group of different volumes, then solve the same task for the rest. Try all group sizes, and keep the lowest price.

## How the code works

1. `total` handles the empty basket, and passes on a sorted one.
2. `_total` counts the volumes. The first candidate for the price is buying everything without a discount.
3. For every possible group size, it takes the volumes that appear most often, one copy each.
4. The price is that of the group plus the best price for the books that are left.
5. The lowest price wins.

## Why it is correct

Every way to buy the books consists of groups of different volumes. The code tries each size for the next group. For a given size, taking the volumes with the most copies is the best choice, because it leaves the most even rest, and an even rest can be grouped in the most ways.

## Complexity

- **Time:** exponential in the number of books in the worst case, because the same rests are solved again and again. The baskets in the tests are small.
- **Space:** O(n) per nested call, and up to n calls deep.

## Edge cases and easy mistakes

- **Always taking the largest group is wrong.** Two groups of 4 cost 5,120, but a group of 5 and one of 3 cost 5,160. This is the whole point of the exercise.
- **Prices are in cents.**
- **An empty basket** costs 0.
- **`Counter` subtraction** drops the volumes that have no copies left.

## Other approaches

- **Greedy, then repair:** build the largest groups, and turn every pair of a 5 and a 3 into two 4s. Very fast, and right for exactly these discounts.
- **Store the results:** use the sorted counts as the key for `cache`. There are few different counts, so large baskets become easy. This is the general solution, and it turns this code into real dynamic programming.
