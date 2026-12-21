## Idea

`zip(*rows)` turns rows into columns, but it needs rows of the same length. So fill up the short rows first. The spaces that were added at the end have to be removed later, and the real ones have to stay. That is why the real ones are marked.

## How the code works

1. Every real space becomes `_`.
2. Each row is filled up with spaces to the length of the longest.
3. `zip(*rows)` gives the columns, which are joined into strings.
4. `rstrip` removes the added spaces at the end, and `_` becomes a space again.
5. The rows are joined with line breaks.

## Why it is correct

After filling up, the character in row `r` and column `c` goes to row `c` and column `r`. At the end of a new row, normal spaces can only come from filling up, because the real ones are marked. Added spaces in the middle stay, as the task wants.

## Complexity

- **Time:** O(r · m) for r rows and a longest row of m characters. This code also looks for the longest row again for every row, which adds O(r²).
- **Space:** O(r · m).

## Edge cases and easy mistakes

- **Real spaces at the end** of a row must be kept. A simple `rstrip` would lose them.
- **An empty text** gives an empty text.
- **A weak point of this solution:** a real `_` in the text comes back as a space. A character that can't appear in the text, such as `\0`, would be a safer mark.
- **`zip` without filling up** cuts everything to the shortest row.

## Other approaches

- **Fill up only as far as needed:** go through the rows from the last to the first, and fill each one up to the longest of all the rows after it. Then no space has to be removed and nothing has to be marked. The cleanest way.
- **`zip_longest` with a special fill value** such as `None`: remove the `None` values at the end, and turn the others into spaces.
