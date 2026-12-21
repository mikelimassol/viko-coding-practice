## Idea

Write the cleaned text into a rectangle, row by row, and read it column by column. The number of columns is the square root of the length, rounded up.

## How the code works

1. `_cleanse` keeps letters and digits, in lower case.
2. `square_size` is the number of columns.
3. `_chunks_of` cuts the text into rows of that length.
4. `zip_longest` goes through the columns, and fills the gaps in the last row with spaces.
5. The columns are joined with a space between them.

## Why it is correct

With `c` columns, where `c` is the square root rounded up, at most `c` rows are needed. So the rectangle is as close to a square as the task wants. `zip_longest` takes the first character of every row, then the second of each, and so on, which is reading by columns.

## Complexity

- **Time:** O(n), apart from the recursion in `_chunks_of`, which copies the rest of the text for every row. That makes O(n · √n).
- **Space:** O(n).

## Edge cases and easy mistakes

- **An empty text** gives an empty result.
- **The last row** is usually too short, and its gaps must become spaces. `zip` would cut off characters.
- **The length of the rectangle** follows from the number of columns, so it needn't be worked out.
- **Text with only punctuation** is empty after cleaning.

## Other approaches

- **Slices with a step:** column `i` is `text[i::columns]`, filled up with `ljust(rows)`. No rows have to be built. The shortest version.
- **`math.isqrt`** avoids rounding problems with `sqrt` for very long texts.
- **A list of lists** that is filled cell by cell: easy to follow, with more code.
