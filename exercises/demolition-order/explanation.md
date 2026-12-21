## Idea

Don't ask which building goes first, but which one goes last. The last one between two standing buildings has both as its neighbours, so its cost is known. And it splits the others into two groups that don't affect each other.

## How the code works

1. The two ends of the street are added as buildings that always stand.
2. `cost[left][right]` is the lowest cost for demolishing everything between these two, while both stand.
3. The gaps are solved from small to large, by the number of places between the two.
4. For each gap, every building in it is tried as the last one: the cost of the left part, plus that of the right part, plus its own days times the width of the gap.
5. The result is the gap from one end of the street to the other.

## Why it is correct

While the last building stands, the ones on its left and on its right never see each other. So each side is a smaller gap of the same kind, and both can be solved on their own. When only the last one is left, its neighbours are `left` and `right`. One of the buildings has to be the last, and all are tried.

## Complexity

- **Time:** O(n³) for n buildings.
- **Space:** O(n²).

## Edge cases and easy mistakes

- **Trying the first one instead** doesn't split the task: the buildings on both sides become neighbours afterwards.
- **Small gaps first**, because the larger ones need them. Going simply row by row from the top would read values that don't exist yet.
- **No buildings:** the cost is 0, as the table starts with zeros.
- **A rule of thumb** such as "the quickest first" isn't always right.

## Other approaches

- **Recursion with `cache`** over `(left, right)`: the same formula, and no need to think about the order.
- **All orders:** O(n!), useful as a check for a few buildings.
