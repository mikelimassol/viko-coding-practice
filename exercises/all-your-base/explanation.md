## Idea

Change in two steps. First turn the digits into an ordinary number, then take that number apart into digits of the new base.

## How the code works

1. Both bases and all the digits are checked.
2. `from_digits` multiplies each digit by the worth of its place and adds them up.
3. `to_digits` takes the remainder of a division by the new base as the last digit, and goes on with the quotient.
4. The digits come out from the last to the first, so the list is turned round.

## Why it is correct

A place is worth the base to the power of its position, so the sum is the value of the number. In the other direction, the remainder is exactly the last digit, and the quotient is the number without it. Repeating that gives all the digits.

## Complexity

- **Time:** O(n + m) steps for n digits in and m digits out. For very long numbers, the calculations themselves get slower too.
- **Space:** O(m).

## Edge cases and easy mistakes

- **Zero:** an empty list, `[0]` and `[0, 0]` all give `[0]`. The loop alone would return an empty list.
- **Zeros at the front** disappear by themselves.
- **The order of the checks** matters when several things are wrong.
- **A digit equal to the base** is already too large.
- **`any(True for ... if ...)`** can simply be `any(... for ...)`.

## Other approaches

- **Horner's method:** `value = value * base + digit` from left to right. No powers and no reversing. Use this one.
- **`divmod`** gives the quotient and the remainder in one step.
- **Without the whole number:** divide the list of digits again and again by the new base. It is needed in languages whose numbers have a limited size, but not in Python.
