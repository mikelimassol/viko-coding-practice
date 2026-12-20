## Idea

A zipper is a place in a tree together with the way back. It holds the part of the tree that you are looking at, and the list of nodes above it. Moving down adds to the list, and moving up takes from it.

## How the code works

1. `from_tree` starts at the root, with no ancestors.
2. `left` and `right` return a new zipper for the child, with the current node added to the ancestors. If there is no child, they return `None`.
3. `up` goes back to the last ancestor, or returns `None` at the root.
4. The `set_...` methods change the current node and return the zipper, so calls can be chained.
5. `to_tree` returns the first ancestor, which is the root.

## Why it is correct

The ancestors are the same dictionaries that make up the tree, not copies. So a change further down is seen from above without any extra work, and `to_tree` returns the whole tree with all the changes. The list always holds the exact way from the root, so `up` leads back to where you came from.

## Complexity

- **Time:** O(d) to move at depth d, because the list of ancestors is copied. Reading and changing a value is O(1).
- **Space:** O(d) for each zipper.

## Edge cases and easy mistakes

- **Moving to a child that doesn't exist** gives `None`, not an empty zipper.
- **Two zippers are equal** here only if they are the same object, so compare the trees.
- **A weak point of this solution:** it changes the tree itself. `from_tree` copies only the top node, so a change further down also changes the caller's tree. A real zipper leaves the original as it is.

## Other approaches

- **Without changing anything:** every `set_...` returns a new node, and `up` builds the parent again with the changed child. For this, each step down must store which side was taken. That is the original idea from functional programming, and it keeps all the older versions valid.
- **Copy the whole tree** with `deepcopy` in `from_tree`: one line, O(n), and the caller's tree is safe.
- **Links to the parent** in every node: easy to move up, but harder to keep right.
