## Idea

Sort the vouchers, and choose them from left to right. Two tricks keep the search small: stop when a voucher is larger than what is left, and skip equal vouchers at the same place.

## How the code works

1. `choose(start, remaining)` looks for vouchers from `start` on that add up to `remaining`.
2. If nothing remains, the combination is stored.
3. A value that is too large ends the loop, because all the later ones are at least as large.
4. A value that equals the one before it in the same loop is skipped.
5. The next call starts at `position + 1`, so each voucher is used once only.
6. At the end, the combinations are sorted by size and then by value.

## Why it is correct

The values are chosen in rising order, so each combination is built in one order only. Equal vouchers are interchangeable: the first one at a place already leads to everything that the second would. So each combination is found exactly once, and none is missed.

## Complexity

- **Time:** O(2^n · n) for n vouchers in the worst case, plus sorting the results.
- **Space:** O(n) besides the result.

## Edge cases and easy mistakes

- **`position > start`** and not `position > 0`. Otherwise, two vouchers of 5 could never be used together.
- **`position + 1`,** because a voucher can be used only once. With `position`, it would be the task with unlimited use.
- **The order of the result** is by size first, so it has to be sorted at the end.
- **Removing repeated values with a set at the start** is wrong: it would throw away real vouchers.

## Other approaches

- **Count the values:** for each different value, decide how many of them to use, from 0 to the number of vouchers. No skipping rule is needed.
- **Collect the results as a set of tuples:** shorter to write, but equal vouchers create the same combination very often.
- **Dynamic programming** answers whether it is possible, or in how many ways. For listing all the combinations it has no advantage.
