## Idea

Work out how far apart the queens are in rows and in columns. They can attack each other if one of the distances is 0, or if both are the same.

## How the code works

1. The constructor checks the row and the column, with a separate message for each mistake.
2. `can_attack` works out both distances without their sign.
3. If both are 0, it is the same square, which is an error.
4. Otherwise the three cases are tested: the same diagonal, the same row, the same column.

## Why it is correct

On a diagonal, each step changes the row and the column by one. So two squares are on the same diagonal exactly when both distances are equal. Because of `abs`, all four directions are covered.

## Complexity

- **Time:** O(1).
- **Space:** O(1).

## Edge cases and easy mistakes

- **The same square** has to be tested first, because it would also count as the same row.
- **Four different messages:** negative is "not positive", and above 7 is "not on board", for row and column.
- **The board goes from 0 to 7**, not from 1 to 8.
- **`if ...: return True else: return False`** can simply return the condition.

## Other approaches

- **Compare sums and differences:** on one kind of diagonal, `row - column` is the same, and on the other `row + column`. Useful when many queens have to be checked, as in the problem with n queens.
- **List all the squares** that a queen can reach, and look for the other one: more work, but also right if other pieces can stand in the way.
