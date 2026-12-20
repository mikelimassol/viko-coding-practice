## Idea

Clean the text, make sure that it has the right form, and work out the checksum with the factors from 10 down to 1. The number is valid if the sum can be divided by 11.

## How the code works

1. The dashes are removed, and the characters put into a list.
2. An `X` in the last place is replaced by `10`.
3. There must be exactly ten entries, and all must be numbers. Otherwise the answer is `False`.
4. Each digit is multiplied by its factor, and the sum is tested.

## Why it is correct

Only the last place may hold an `X`, and only there is it replaced. An `X` anywhere else fails the test for digits. So after the check, all ten values are right, and the formula can be used as it is.

## Complexity

- **Time:** O(n) for a text of n characters.
- **Space:** O(n).

## Edge cases and easy mistakes

- **An empty text:** `chars and ...` prevents an error for `chars[-1]`.
- **`X` in the middle**, or as the only character, isn't valid.
- **Too long or too short:** `zip` would ignore that, so the length has to be checked.
- **The list is needed**, because `10` has two characters. In a string, the length would change.
- **A small `x`** isn't valid.

## Other approaches

- **A regular expression:** `\d{9}[\dX]` with `fullmatch` after removing the dashes. The form is checked in one line.
- **Running sums:** add up the running total of the digits. Each digit is then counted as often as its factor says, without multiplying.
- **Convert first:** turn each character into a number, with 10 for an `X` in the last place, and stop at the first one that isn't allowed.
