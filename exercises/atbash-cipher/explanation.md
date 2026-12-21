## Idea

The cipher swaps `a` with `z`, `b` with `y` and so on. Doing it twice gives the original text back, so encoding and decoding share the same function. Encoding only adds the spaces.

## How the code works

1. `str.maketrans` builds a table from the alphabet to the reversed alphabet.
2. `base_trans` drops everything that isn't a letter or a digit, turns the rest into small letters and applies the table.
3. `encode` cuts the result into groups of 5 and puts spaces between them.
4. `decode` only needs `base_trans`, because it also drops the spaces.

## Why it is correct

The letter at position `i` becomes the one at position `25 - i`. Applying this again gives `25 - (25 - i) = i`, so the table is its own reverse. Digits aren't in the table, and `translate` leaves them alone.

## Complexity

- **Time:** O(n).
- **Space:** O(n) for the new text.

## Edge cases and easy mistakes

- **The last group** may be shorter than 5. A slice that goes past the end just gives what is left.
- **No extra space at the end:** `join` puts spaces only between groups. Adding one after every fifth character leaves one too many when the length is a multiple of 5.
- **Digits** stay as they are, and count towards the groups of 5.
- Remove the punctuation **before** making the groups, or they will be too short.

## Other approaches

- **Arithmetic:** `chr(219 - ord(char))` swaps a small letter, because `ord("a") + ord("z")` is 219. It needs no table, but the number has to be explained.
- **A dictionary** built with `zip` works the same way. `translate` is the standard tool for this, and faster.
