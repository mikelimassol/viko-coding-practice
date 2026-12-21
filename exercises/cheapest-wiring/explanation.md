## Idea

Begin with the free cables. Then go through the offers from cheap to expensive, and take each one that joins two groups that aren't connected yet. This is Kruskal's algorithm.

## How the code works

1. `above` and `top` form a union-find: each group of connected buildings has one at the top.
2. The existing cables come first, with a cost of 0, and then the offers by price.
3. If both ends have the same top, the cable is useless. Otherwise the groups are joined, and the cost is added.
4. `groups` counts how many groups are left. With one group, everything is connected.

## Why it is correct

Look at two separate groups at any moment. They have to be joined in the end, and the cheapest cable that leaves one of the groups is always part of some best solution: any other cable that does the same job could be swapped for it without paying more. Going by price takes exactly these cables. The existing ones cost nothing, so using them first never hurts.

## Complexity

- **Time:** O((b + e + o) log) for b buildings, e existing cables and o offers, with the sorting as the main part.
- **Space:** O(b + e + o).

## Edge cases and easy mistakes

- **Not all connected:** more than one group is left, so the result is `None`. Returning the total would be wrong.
- **Several offers for the same pair:** the cheapest one comes first, and the others are then useless.
- **Existing cables may form circles**, which does no harm.
- **One building** needs nothing.

## Other approaches

- **Prim's algorithm:** start with one group, and always add the cheapest cable that leaves it, using a heap. The same speed, and better if there are cables between nearly all pairs.
- **Stop as soon as one group is left:** saves the rest of the offers, but not the sorting.
