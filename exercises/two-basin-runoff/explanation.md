## Idea

Checking from each square where its water goes repeats a lot of work. Turn it round: start at the river and climb, always to squares that are at the same height or higher. This finds all the squares that drain into the river. Do the same for the canal.

## How the code works

1. `climb` starts with all the squares of one edge column.
2. It takes a square, looks at its four neighbours, and adds those that are inside, new, and not lower.
3. This is done from the first column and from the last.
4. The squares in both sets are `both`. The squares in neither are all the rest.
5. Taking `both` away from each set leaves those that reach only one.

## Why it is correct

Water runs from a square to its neighbour if the neighbour isn't higher. Going the other way, you can step to a square if it isn't lower. So every way up from the edge is a way down for the water, and the other way round. `climb` therefore finds exactly the squares that drain to its edge.

## Complexity

- **Time:** O(s) for s squares, with each one visited at most twice.
- **Space:** O(s).

## Edge cases and easy mistakes

- **Equal heights** let the water through, so the comparison is `>=`. Without the set `reached`, a flat area would be an endless loop.
- **One column** belongs to both edges, so every square counts as `both`.
- **Only the first and last columns** are edges. The top and the bottom aren't.
- **Negative indexes** are valid in Python, so the check for the border is really needed.

## Other approaches

- **A search from each square:** O(s²). Right, but slow on large maps.
- **Recursion with stored results** is tempting, but flat areas make squares depend on each other in circles, so it gives wrong results.
- **A queue instead of the stack:** the same squares in another order.
