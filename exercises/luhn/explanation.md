## Idea

From the right, every second digit is doubled. Whether a position counts from the right depends on the length, so it can be worked out in advance, and the number can be read from left to right.

## How the code works

1. The spaces are removed. Only digits and at least two of them are allowed. Otherwise `checksum` stays at -1.
2. `cadence` is the remainder of the length divided by 2. Positions with the same remainder are doubled.
3. If a doubled digit is above 9, 9 is subtracted.
4. `valid` tests whether the sum can be divided by 10.

## Why it is correct

The last position is `length - 1`, and it isn't doubled. The one before it, `length - 2`, is, and it has the same remainder as `length`. So are all those two steps further left.

For invalid input, the sum is -1. In Python, `-1 % 10` is 9, so it counts as not valid.

## Complexity

- **Time:** O(n).
- **Space:** O(n) for the text without spaces.

## Edge cases and easy mistakes

- **A single 0** isn't valid, although its sum would be 0.
- **Counting from the left** works only for an even length.
- **Other characters**, such as dashes or letters, make the number invalid.
- **Subtracting 9** is the same as adding the two digits: 16 gives 7 both ways.
- **`isdigit`** also accepts characters such as `²`, which `int` refuses. `isdecimal` is safer.

## Other approaches

- **Turn the digits round:** `digits[::-1]`, with the plain sum of `[::2]` and the doubled one of `[1::2]`. No `cadence`, and easier to read.
- **A table for doubled digits:** `"0246813579"[digit]` replaces the condition.
- **`sum(divmod(2 * digit, 10))`** adds the two digits without a condition.
