## Idea

For every possible day to sell, the best day to buy is the cheapest day before it. Remember that cheapest day while walking through the prices once, and no pair of days has to be compared twice.

## How the code works

1. `cheapest_day` is the day with the lowest price so far, counted from 1.
2. If today's price is as low or lower, today becomes the cheapest day.
3. Otherwise, selling today would earn `price - cheapest`. If that is more than `most`, store the profit and the two days.
4. `best` stays `None` if no trade ever earns anything.

## Why it is correct

Every trade has one selling day. When the loop reaches it, `cheapest_day` gives the highest profit that any trade ending on that day can have. So the best trade overall is among those that are checked.

The ties also work out. Only a strictly higher profit replaces the best, so the earliest selling day wins. An equally low price moves `cheapest_day` forward, so the grain is kept for the shortest time.

## Complexity

- **Time:** O(n), one pass.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Prices that only fall or stay the same** give `None`, not a trade with no profit.
- The days count from 1, while list positions count from 0. `enumerate(..., start=1)` handles one side and `cheapest_day - 1` the other.
- Taking the lowest and the highest price of the whole year is wrong, because the highest may come first.
- With `<` instead of `<=` for the cheapest day, ties would keep the grain longer than needed.

## Other approaches

- **All pairs of days:** O(n²). Simple, but too slow for long lists.
- **Largest sum of daily changes:** the profit is the best run in the list of price differences, which is Kadane's algorithm. It is the same O(n), with more to keep track of for the days.
- If any number of trades were allowed, you would add up every rise. With a limit on the trades or rest days, it becomes dynamic programming.
