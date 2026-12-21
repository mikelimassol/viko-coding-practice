## Idea

Place the guards row by row. For each free column in the row, check whether a guard above can see it. If not, place one, and go on to the next row. Then take the guard away again and try the next column.

## How the code works

1. Three sets note what is taken: the columns, and the diagonals in both directions.
2. All the squares of a falling diagonal have the same `row - column`, and all those of a rising one the same `row + column`.
3. `ways(row)` returns in how many ways this row and all those below can be filled. After the last row, that is 1.
4. A square with a statue, or one that is seen, is skipped.
5. Otherwise the guard is added to the sets, the next row is counted, and the guard is taken back.

## Why it is correct

There is exactly one guard per row, so no two are in the same row. The three sets rule out the other directions. Every way to place the guards is built row by row in exactly one order, so it is counted once. A conflict can't be removed by adding more guards, so it is right to give up at once.

## Complexity

- **Time:** at most O(n!), and much less in practice.
- **Space:** O(n).

## Edge cases and easy mistakes

- **Statues don't block the view.** Two guards with a statue in between still see each other.
- **Remove the guard from all three sets** after the call.
- **Mirrored ways** count separately.
- **A hall of 2 by 2 or 3 by 3** has no solution.

## Other approaches

- **Bits instead of sets:** three whole numbers hold the columns and diagonals, and move by one place per row. The same search, several times faster.
- **Use symmetry** and count only half of the first row: not possible here, because the statues may not be symmetric.
- **Check all guards above** for every square: no sets are needed, with O(n) per check.
