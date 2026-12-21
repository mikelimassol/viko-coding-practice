## Idea

Each binary digit switches one action on or off. Pair the digits with the actions, keep those that are on, and turn the list round if the first digit says so.

## How the code works

1. The digits are turned into `True` and `False`. The first one goes to `reverse`, and the other four to `bits`.
2. `GESTURES` is written from the highest digit to the lowest, so it fits the digits from left to right.
3. The list comprehension keeps the actions whose bit is set.
4. The actions are now in the opposite order. So the list is turned round when `reverse` is **not** set.

## Why it is correct

The text has five digits: 16, 8, 4, 2 and 1. The last four belong to jump, close your eyes, double blink and wink, which is the order in `GESTURES`. The handshake starts with the lowest digit, so the normal order is the list backwards, and the reversed order is the list as it is.

## Complexity

- **Time:** O(1), because there are always five digits.
- **Space:** O(1).

## Edge cases and easy mistakes

- **The two reversals** are easy to mix up. The code reads from the highest digit, so it has to reverse in the normal case.
- **The text needs all five digits.** With fewer, the first one would be taken for `reverse`.
- **`"10000"`** means "reverse nothing", so the result is an empty list.

## Other approaches

- **With a number:** `value = int(binary_str, 2)`, then test `value & (1 << i)` for each action in the natural order, and reverse if `value & 16`. This works for any number of digits, and shows the idea of bits more clearly.
- **`itertools.compress(GESTURES, bits)`** replaces the list comprehension.
