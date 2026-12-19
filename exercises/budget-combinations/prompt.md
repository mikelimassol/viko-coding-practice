At a fair, every ride has a price in tokens, and you can go on a ride as often as you like. Tokens can't be exchanged back into money, so you want to spend **all** of them.

## Your task

`prices` holds the price of each ride, and `budget` is the number of tokens you have. Return **every combination of prices that adds up to exactly `budget`**.

- A price can be used any number of times.
- The order of the rides doesn't matter, so each combination is listed **once**, with its prices from low to high.
- Two rides may have the same price. That gives no extra combinations.
- Sort the combinations the way Python sorts lists: by the first price, then by the second, and so on.
- If nothing fits, return an empty list.
