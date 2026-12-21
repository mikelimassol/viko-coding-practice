## Idea

In preorder, the first value is always the root. In inorder, everything left of the root belongs to its left part, and everything right of it to the right part. So the two lists together show where to split, and each part is the same task again.

## How the code works

1. Three checks make sure that the lists have the same length, the same values, and no repeats.
2. Empty lists give an empty tree, `{}`.
3. The first value of the preorder is the root, and its position in the inorder splits that list.
4. The preorder is split by picking the values that are in each half.
5. Both parts are built by recursive calls.

## Why it is correct

Preorder lists the root, then the whole left part, then the whole right part. Picking values for one part doesn't change their order, so each call gets a correct preorder and inorder of its part. The values are different, so the root has exactly one position, and there is only one possible tree.

## Complexity

- **Time:** O(n²) for balanced trees and up to O(n³) for a long chain, because `in` searches a list for every value on every level.
- **Space:** O(n²) in the worst case, for the copies of the lists.

## Edge cases and easy mistakes

- **Repeated values** make the tree ambiguous, so they are refused.
- **The order of the checks** decides which error is raised.
- **`preorder.pop(0)`** changes the caller's list. `value, *rest = preorder` wouldn't.
- **The checks run again on each level**, although only the first call needs them.

## Other approaches

- **A dictionary and two borders:** store the position of each value in the inorder once, and take the roots from the preorder one after another. Pass only the borders of the part. O(n), without any copies, and the version that interviewers want to see.
- **Split by length:** the left part has `index` values, so the preorder splits into `preorder[1:index + 1]` and the rest. A small change that removes the search, for O(n²) at worst.
