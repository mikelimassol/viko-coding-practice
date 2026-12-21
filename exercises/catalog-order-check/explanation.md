## Idea

Every node restricts all the numbers below it, not just its children. So pass the allowed range down: going left lowers the upper limit, and going right raises the lower one.

## How the code works

1. `fits` gets a node, the lowest number allowed, and a limit that must not be reached. `None` means there is no restriction.
2. An empty place always fits.
3. If the number is outside the range, the answer is `False`.
4. The left part must stay below the node's number. The right part must be at least that number.

## Why it is correct

The range that arrives at a node contains the rules of all the nodes above it, because each of them has narrowed it on the way. So a number is allowed exactly when it breaks none of their rules. If that is true for every node, the whole tree is in order.

## Complexity

- **Time:** O(n), and less if a mistake is found early.
- **Space:** O(d) for a tree of depth d.

## Edge cases and easy mistakes

- **Comparing only with the children** is the classic mistake. A number deep on the left may be larger than the root without any pair of neighbours looking wrong.
- **Equal numbers** belong on the right: `<` on one side, `>=` on the other.
- **`if lowest`** would treat a limit of 0 as no limit, so compare with `None`.
- **An empty catalog** is fine.

## Other approaches

- **Read the tree in order** and check that the numbers never go down. With equal numbers this isn't enough here: an equal number on the left is wrong, but the list looks the same.
- **Use `-inf` and `inf`** as the first limits: no checks for `None`.
- **Compare with the highest on the left and the lowest on the right**, worked out from the bottom up. Also O(n), with more to return.
