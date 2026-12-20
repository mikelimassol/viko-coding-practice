## Idea

Go through the days, and for each one find the best stretch that ends there. It is either this day alone, or this day added to the best stretch that ended the day before. This is known as Kadane's algorithm.

## How the code works

1. `total` is the profit of the best stretch that ended the day before, and `first` its first day.
2. If that total is 0 or less, it doesn't help, so a new stretch starts today.
3. Add today's result.
4. Compare with the best so far: a higher total wins, and for the same total the shorter one.

## Why it is correct

A stretch that ends today consists of today and maybe some days before. The days before are worth keeping only if they add something, and the best that they can add is `total`. So each day gets its best end, and the best of all the ends is the answer.

Dropping a total of exactly 0 as well keeps the stretch as short as possible. On a full tie, the first one stays.

## Complexity

- **Time:** O(n).
- **Space:** O(1).

## Edge cases and easy mistakes

- **Only losses:** the answer is the single day with the smallest loss. Starting with `most = 0` and comparing only totals would return nothing, hence `best is None`.
- **Days that add 0** at the start of a stretch make it longer for no gain. `total <= 0` removes them, while `< 0` wouldn't.
- **The days count from 1.**
- **Resetting `total` after adding** a negative day, as some versions do, loses the case with only losses.

## Other approaches

- **Running totals:** the profit of a stretch is the difference of two totals, so remember the lowest total so far. Also O(n), and it extends to other questions about sums.
- **Divide in the middle:** the best stretch is on the left, on the right, or crosses the middle. O(n log n).
- **All stretches:** O(n²) with a running sum.
