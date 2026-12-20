## Idea

The car enters each square from below or from the left. So the number of routes to a square is the sum of the numbers for these two squares. Go through the map from the bottom row up, and one row of numbers is enough.

## How the code works

1. `routes` holds the numbers for the row below. It starts with a 1 in the first column, as if the car came from below the map.
2. The rows are read from the last to the first.
3. A closed square gets 0.
4. For any other square, `routes[column]` already holds the number from below. The one from the left is added.
5. The last entry is the top right square.

## Why it is correct

Each route to a square has one last move, up or to the right. So the routes split into two groups without overlap. When a square is handled, the square on its left already has its new value, and its own entry still has the value from the row below. These are just the two numbers needed.

## Complexity

- **Time:** O(rows · columns).
- **Space:** O(columns).

## Edge cases and easy mistakes

- **The start is at the bottom left**, so the rows have to be reversed.
- **A closed first square:** its 1 becomes 0, and everything after it is 0 too.
- **The first column** has no left neighbour. Without `column > 0`, the index `-1` would read the last column.
- **A single open square** has one route.

## Other approaches

- **A full table:** easier to draw and to check, with O(rows · columns) space.
- **Recursion with `cache`:** "routes from this square to the goal", limited in depth.
- **A formula:** without closed squares, the number is `comb(rows + columns - 2, rows - 1)`.
