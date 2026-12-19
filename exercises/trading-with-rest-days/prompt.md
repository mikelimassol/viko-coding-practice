An antique dealer buys and sells old clocks. The price of a clock changes every day, and there is only room for **one clock at a time** in the shop. After every sale, the dealer closes the shop and **rests** for some days.

## Your task

`prices` holds the price of a clock on each day. After a sale on day `d`, the days from `d + 1` to `d + rest` are rest days, on which the dealer buys nothing. Return the **highest total profit** that the dealer can make.

- The dealer has no clock at the start, and can buy and sell as often as they like.
- A clock is sold on a later day than it was bought.
- If there is no way to make a profit, return 0.
