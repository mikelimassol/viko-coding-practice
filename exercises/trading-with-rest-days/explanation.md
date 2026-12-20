## Idea

On each day, the dealer either has a clock or not. Keep the highest profit for both situations, and work out from the day before what selling, buying or waiting would give.

## How the code works

1. `without[d]` is the highest profit after day `d` with no clock. `holding` is the highest profit with one, where the price paid is already taken off.
2. Selling today gives `holding` plus the price.
3. To buy today, the last sale must be at least `rest + 1` days ago. `before` is the profit from that time.
4. `holding` becomes the better of keeping the clock and buying a new one.
5. `without` becomes the better of doing nothing and selling.

## Why it is correct

After each day, the dealer is in one of the two situations, and got there by waiting or by one deal. All these ways are compared. `without[d]` never goes down, so reading it at `day - rest - 1` covers every sale up to that day. The rest days are therefore always kept.

## Complexity

- **Time:** O(n).
- **Space:** O(n) for `without`. Only the last `rest + 1` values are really needed.

## Edge cases and easy mistakes

- **Sell before updating `holding`**, so that a clock isn't bought and sold on the same day.
- **`day > rest`:** near the start, there was no earlier sale, so the profit is 0. Without the check, a negative index would read the wrong day.
- **No rest days:** `rest = 0` reads the day before, as it should. A clock can't be bought on the day of a sale, but that would bring no more than keeping the old one.
- **Falling prices:** the profit stays 0.

## Other approaches

- **Three situations** instead of a list: holding, resting and free. Good for a rest of one day, but awkward for any number.
- **For each day of sale, try all the days to buy:** O(n²), and easy to see that it is right.
- **Adding up every rise** is right only without rest days.
