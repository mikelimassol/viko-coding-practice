## Idea

Go through the symbols from the largest to the smallest, and take each one as often as it fits. The special forms such as `IV` and `CM` are simply treated as symbols of their own.

## How the code works

1. The table holds the values with their symbols, in falling order. The six forms with a smaller symbol in front are included.
2. While the rest of the number is at least the value, add the symbol and subtract the value.
3. Then go on to the next smaller value.

## Why it is correct

A roman number is written from large to small, and always uses the largest symbol that still fits. With 900, 400, 90, 40, 9 and 4 in the table, no symbol can be needed four times: what would be `IIII` is caught by `IV` before. So each number gets its one correct form.

## Complexity

- **Time:** O(1), because the numbers only go up to 3,999 and have at most 15 symbols.
- **Space:** O(1).

## Edge cases and easy mistakes

- **The order of the table** matters: 900 has to come before 500, or 900 becomes `DCCCC`.
- **`while`, not `if`:** M, C, X and I may be repeated.
- **0 has no form** in roman numerals, and gives an empty text here.

## Other approaches

- **One digit at a time:** a table for the thousands, hundreds, tens and ones each, put together with `divmod`. No loop for repeating, and easy to check.
- **`count, number = divmod(number, value)`** and `symbol * count` replace the inner loop.
- **Write `I` n times and replace:** `IIIII` with `V`, and so on. Fun, but slow.
