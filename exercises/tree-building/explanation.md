## Idea

Create a node for every record first, and link each one to its parent afterwards. If the records are handled in order of their IDs, the children end up sorted without any further work.

## How the code works

1. `validate_record` checks each record: only the root is its own parent, and every other parent has a smaller ID.
2. Two dictionaries hold the parent and the node of each ID.
3. The sorted IDs must be 0, 1, 2 and so on without gaps. Comparing each one with its position checks that.
4. The node with ID 0 becomes the root. All the others are added to the children of their parent.

## Why it is correct

All the IDs from 0 to n - 1 exist, and each parent has a smaller ID than its child. So every parent exists, and following the parents always leads down to 0. That means there are no loops and no separate parts, which makes it a tree.

The nodes are added in rising order, so each list of children is sorted.

## Complexity

- **Time:** O(n log n) for sorting the IDs. Everything else is O(n).
- **Space:** O(n).

## Edge cases and easy mistakes

- **No records** give `None`.
- **Repeated IDs** and **gaps** both show up as an ID that doesn't fit its position.
- **A missing root:** the first ID isn't 0.
- **The records may come in any order**, so a child can appear before its parent. That is why all the nodes are created first.

## Other approaches

- **Sort the records themselves by ID** and use a list of nodes, where the position is the ID. No dictionaries are needed, and all the checks fit into one loop.
- **No sorting:** there must be exactly the IDs 0 to n - 1, so put each record in its place in a list. O(n).
- **Search the records for the children of each node:** O(n²), which is the kind of code this exercise starts from.
