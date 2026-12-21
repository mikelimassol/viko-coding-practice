## Idea

A word lies on a straight line. So its first letter and its direction decide everything. Try every position with all eight directions, and compare letter by letter.

## How the code works

1. `Point` can be added and subtracted, so a step is `current += direction`.
2. `find_char` returns the letter at a position, or `None` outside the grid.
3. `find` follows the word from one position in one direction, and gives up at the first wrong letter.
4. At the end, `current` is one step too far, so the last letter is at `current - direction`.
5. `search` tries all positions and directions, and returns the first match or `None`.

## Why it is correct

If the word is in the grid, it starts at some position and runs in one of the eight directions. This pair is tried, and every letter matches. If there is no such pair, every attempt fails at some letter.

## Complexity

- **Time:** O(c · l) for c cells and a word of l letters. Most attempts end at the first letter.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Words can run backwards** and diagonally, so there are eight directions.
- **`Point(x, y)`,** but `rows[y][x]`. Mixing these up only shows in grids that aren't square.
- **Negative positions:** without the check, Python would read from the other end of the row.
- **The end position** is the last letter, not the place after it.

## Other approaches

- **Check the first letter before trying the directions:** a small change that saves most of the work.
- **Search in text lines:** build all rows, columns and diagonals as strings, and use `in` for the word and its reverse. Fast, but finding the positions takes some arithmetic.
- **A trie** pays off if many words are searched in the same grid.
