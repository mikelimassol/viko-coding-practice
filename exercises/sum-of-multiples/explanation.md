## Idea

Go through all the numbers below the limit, and add those that can be divided by at least one of the given values.

## How the code works

1. `range(limit)` gives the numbers from 0 up to the one before the limit.
2. `any` tests whether one of the values divides the number. A value of 0 is left out.
3. `sum` adds up the numbers that pass.

## Why it is correct

Each number is looked at once only. So even if it is a multiple of several values, it is added just once. `any` stops at the first value that fits.

## Complexity

- **Time:** O(n · m) for a limit n and m values.
- **Space:** O(1).

## Edge cases and easy mistakes

- **A value of 0** would cause a division by zero. It only has the multiple 0, so it adds nothing.
- **The limit itself** doesn't count.
- **No values:** `any` of nothing is `False`, so the sum is 0.
- **Adding the sums for each value** counts common multiples more than once.

## Other approaches

- **A set of all the multiples:** `{n for value in values if value for n in range(value, limit, value)}`, and its sum. It visits only real multiples, so it is faster for large values. The set removes the repeats.
- **A formula:** the sum of the multiples of one value can be worked out directly. Common multiples then have to be subtracted and added again in turn. No loop over the numbers, but 2^m groups of values. Good for a huge limit and very few values.
