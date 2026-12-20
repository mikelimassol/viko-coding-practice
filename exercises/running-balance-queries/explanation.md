## Idea

Work out once how much the balance has changed after each day. The change over a period is then the total at its end minus the total just before its start.

## How the code works

1. `totals[d]` is the sum of the first `d` days. `totals[0]` is 0.
2. For a period, the total up to `last` includes everything. The total up to `first - 1` is what came before.
3. Both are limited to the number of days with `min`, so days without an entry add nothing.

## Why it is correct

The days up to `last` consist of the days before `first` and the period itself. Subtracting the first part leaves the period. Days after the end of the book don't change the balance, so their total is the same as that of the last day.

## Complexity

- **Time:** O(n + q) for n days and q periods, with O(1) for each period.
- **Space:** O(n) for the totals.

## Edge cases and easy mistakes

- **`first - 1`**, not `first`: the first day belongs to the period.
- **The extra 0 at the start** makes a period from day 1 work without a special case.
- **A period completely after the book** gives 0, because both totals are the same.
- Days count from 1, and list positions from 0. With the extra entry at the start, `totals[d]` fits the day numbers.

## Other approaches

- **`itertools.accumulate(changes, initial=0)`** builds the same list in one line.
- **Add up each period:** O(n) for each one, which is too slow for many long periods.
- **A Fenwick tree** is needed if the changes of past days can be corrected in between. Each question and correction is then O(log n).
