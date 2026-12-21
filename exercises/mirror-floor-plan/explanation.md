## Idea

Mirroring a plan means swapping left and right in every hall. Visit each hall once, and swap its two doors, unless it is one of those that are kept.

## How the code works

1. `kept` becomes a set, so each lookup is fast.
2. `mirror` does nothing for an empty place.
3. It swaps the two sides of a hall that isn't kept. Python exchanges both in one line.
4. Then it does the same for both sides.
5. The entrance itself stays the same node, so it is returned.

## Why it is correct

Each hall decides only about its own doors. Whatever is behind them moves along as a whole, and is then mirrored on its own. So the order in which the halls are visited doesn't matter. A kept hall is skipped, but the halls behind it are still visited.

## Complexity

- **Time:** O(n + k) for n halls and k kept ones.
- **Space:** O(d + k) for a depth of d.

## Edge cases and easy mistakes

- **Stopping at a kept hall** is wrong: only its own doors stay.
- **Swapping in two steps** without a helper variable loses one side: after `hall.left = hall.right`, both are the same.
- **`hall.val in kept` on a list** is O(k) for every hall.
- **Numbers that aren't in the plan** are never looked up, so they do no harm.

## Other approaches

- **A stack instead of recursion:** put the entrance on it, take a hall off, swap, and add its children. Good for very deep plans.
- **Build a new tree** and leave the old one unchanged: safer when others use the plan too, with O(n) more space.
