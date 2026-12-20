## Idea

Go through the chart one level at a time. From the list of all the positions on a level, build the list for the next one by collecting the children from left to right.

## How the code works

1. `level` starts with the boss, or is empty for an empty chart.
2. The numbers of the level are added to the result, without the zeros.
3. The next level consists of the children of all the nodes, the vacant ones included.
4. The loop ends when there are no more children.

## Why it is correct

If a level is in order from left to right, the next one is too, because the children are collected in the order of their parents, with the left one first. Vacant positions stay in `level`, so the people below them are found. They are only left out of the numbers.

## Complexity

- **Time:** O(n).
- **Space:** O(n), because the widest level may hold half of all the nodes.

## Edge cases and easy mistakes

- **Removing vacant positions too early** loses everybody below them.
- **A level with only vacant positions** gives an empty list, and must not be skipped.
- **An empty chart** has no levels, so the result is `[]` and not `[[]]`.
- **`if child`** would also work for nodes, but `is not None` says what is meant.

## Other approaches

- **A `deque`:** take as many nodes from the front as the level had when it began. The usual version in interviews, with the same steps.
- **Go deep first with the level as a number:** add to `levels[depth]`, and create the list when a depth is reached for the first time. Short, and it uses only O(d) extra space.
