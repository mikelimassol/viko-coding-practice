## Idea

All the cells change at the same time. So count the neighbours in the old grid, and write the new states into a new one.

## How the code works

1. `count_neighbors` adds up the eight cells around a position, if they are inside the grid. A living cell is 1, so the sum is the number.
2. For every cell, the rules are applied: a living cell stays alive with 2 or 3 neighbours, and a dead one comes to life with exactly 3.
3. In all other cases, the new state is 0.

## Why it is correct

Each new state depends only on the old grid, which is never changed. So the order in which the cells are handled makes no difference, which is the same as changing them all at once.

## Complexity

- **Time:** O(rows · columns), with eight neighbours each.
- **Space:** O(rows · columns) for the new grid.

## Edge cases and easy mistakes

- **Changing the grid in place** is the classic mistake: the next cells would count new states.
- **Negative indexes** would read from the other side of the grid, so the check for the border is needed.
- **An empty grid** gives an empty list. Without the check, `matrix[0]` fails.
- **The cell itself** isn't one of its neighbours.

## Other approaches

- **A shorter rule:** alive if there are 3 neighbours, or 2 and the cell is alive.
- **In place with extra states:** mark "was alive, now dead" and the opposite with other numbers, and tidy up in a second pass. O(1) extra space, a popular follow-up question.
- **Only a set of living cells:** count with a `Counter` how often each position is a neighbour. It suits a huge, mostly empty grid, and even one without borders.
