## When to use it

When things are connected: cells in a grid, courses with prerequisites, machines on a network. Breadth-first search finds the fewest steps from a start; depth-first search explores everything reachable; a topological order lists the nodes so every edge points forward.

## How to spot it

- A grid where neighbours are up, down, left and right.
- "How many groups", "how far", "how long until everything is reached".
- Dependencies: "A must come before B".

## Template

```python
from collections import deque

def steps_from(grid, starts):
    rows, cols = len(grid), len(grid[0])
    distance = {start: 0 for start in starts}  # several starts spread at once
    queue = deque(starts)
    while queue:
        row, col = queue.popleft()
        for r, c in ((row + 1, col), (row - 1, col), (row, col + 1), (row, col - 1)):
            if 0 <= r < rows and 0 <= c < cols and grid[r][c] != "#" and (r, c) not in distance:
                distance[(r, c)] = distance[(row, col)] + 1
                queue.append((r, c))
    return distance
```

For an order of dependencies, count each node's incoming edges, start with those at zero, and lower the counts as you take nodes out. If some nodes are never taken, there is a cycle.

## Common mistakes

- Marking a node as visited when it is taken out of the queue instead of when it is added, so it is queued many times.
- Using a `list` as a queue: `pop(0)` is O(n). Use `collections.deque`.
- Recursive DFS on a large grid hitting the recursion limit.
- Forgetting nodes with no edges at all.
