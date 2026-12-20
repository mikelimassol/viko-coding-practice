## Idea

A series of length `k` can start at any position that leaves `k` characters to the end. Go through those positions and cut out a slice at each one. Most of the work is checking the input.

## How the code works

1. Four checks raise a `ValueError` with the right message: an empty text, a length of 0, a negative length, and a length greater than the text.
2. The list comprehension goes through the start positions `0` to `len(series) - length`.
3. `series[idx:idx + length]` cuts out the characters. The end of a slice isn't included, so the slice has exactly `length` characters.

## Why it is correct

A text of `n` characters has `n - k + 1` starts that leave room for `k` characters, and `range(n - k + 1)` gives exactly these, in order. Each start gives a different series, so none is missing or repeated. Equal texts may still appear twice, and they should.

## Complexity

- **Time:** O(n · k), because each of the up to n slices copies k characters.
- **Space:** O(n · k) for the result.

## Edge cases and easy mistakes

- **Forgetting the `+ 1`** loses the last series. When the length equals the length of the text, there would be none at all.
- **Slices never fail:** `"123"[2:9]` is `"3"`. A range that is too long gives short pieces instead of an error.
- The text is checked for being empty first, because then every length would be too long and the message would be wrong.

## Other approaches

- **`zip` with shifted copies:** `zip(*(series[i:] for i in range(length)))` gives tuples of characters, which have to be joined again. Clever, but harder to read.
- **A generator** with `yield` saves memory when the series are used one at a time. The checks would then only run when the first one is requested.
