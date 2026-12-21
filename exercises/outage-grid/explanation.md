## Idea

Between two walls in a row, either all servers lose their power or none does. The same is true for the columns. So cut every line at the walls, and look in each part for a broken server.

## How the code works

1. `cut_off` splits a line at the `#` characters.
2. For each part, it adds one value per square: whether there is an `x` in it. Then comes a `False` for the wall.
3. `across` does this for all the rows, and `down` for all the columns, which `zip(*grid)` gives.
4. In the result, a square is an `x` if one of the two says so. Otherwise it stays as it was.

## Why it is correct

The power cut runs from a broken server in both directions up to the next wall. So it covers precisely the part between two walls in which the server stands. A square is without power exactly when there is a broken server in its part of the row or of the column.

Only the original grid is read, so servers that only lose their power don't cut off others.

## Complexity

- **Time:** O(rows · columns), as each square is in one part of a row and one of a column.
- **Space:** O(rows · columns).

## Edge cases and easy mistakes

- **Changing the grid while reading it** would spread the cut too far.
- **Walls** get `False` in both directions, so they stay.
- **Two walls next to each other** give an empty part, which adds nothing.
- **`down[column][row]`:** the indexes are swapped, because each entry is a column.

## Other approaches

- **Walk from each broken server** in four directions: easy, but slow for rows with many broken servers, unless you stop at the next one.
- **Four passes:** carry a value along from the left, right, top and bottom, and reset it at walls. The same speed, without splitting.
- **Without walls**, it would be enough to remember the rows and columns with a broken server.
