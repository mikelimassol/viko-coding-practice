## Idea

Give the top lantern column 0. A lantern on the left hangs one column further left, and one on the right one further right. Going through the tree level by level fills every column in the right order.

## How the code works

1. `level` holds the lanterns of the current level with their columns, from left to right.
2. The number of each lantern is added to its column.
3. Its children go into `below`, with `column - 1` and `column + 1`.
4. After the last level, the columns are sorted from left to right.

## Why it is correct

Higher levels are handled first, so they come first in each column. Within a level, the order follows the tree from left to right, because the children are added in the order of their parents. So two lanterns at the same place are in the order that the task asks for.

## Complexity

- **Time:** O(n). Sorting the columns adds O(c log c) for c columns, which is small compared with n for most trees.
- **Space:** O(n).

## Edge cases and easy mistakes

- **Going deep first** gives the wrong order: a lantern far down on the left would be listed before a higher one that is reached later.
- **Two lanterns at the same place** have the same level and column. They must not be sorted by their number.
- **Columns have no gaps**, because each step moves by one. So every column has at least one lantern.
- **No lanterns** give an empty list.

## Other approaches

- **Note the lowest and highest column** while walking, and go from one to the other: no sorting is needed.
- **Go deep first and store the level as well**, then sort each column by level. The sort keeps the order from left to right for equal levels. Slower, but also right.
- **A `deque`** instead of two lists: the same order, with one loop.
