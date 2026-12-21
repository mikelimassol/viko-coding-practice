## Idea

Count from the bottom up how many of the two people are in each part of the chart. The first node that has both below it is the lowest common manager.

## How the code works

1. `wanted` is a set with the two numbers. If both are the same person, it has one entry.
2. `count_wanted` returns how many of them are in the part that starts at a node, the node itself included.
3. `below` counts only the two parts under the node. If everybody is there and no manager has been found yet, this is the one.
4. The node itself is added only when returning.

## Why it is correct

A person is above both exactly when both are somewhere below them. The function finishes the lower nodes before the higher ones, so the first one that fits has no other that fits below it. Higher managers fit too, but by then `manager` is set.

The node isn't counted in `below`, so nobody is their own manager.

## Complexity

- **Time:** O(n), with each node visited once.
- **Space:** O(d) for the nested calls.

## Edge cases and easy mistakes

- **One works for the other:** the usual version of this task would return the higher of the two. Here it has to be somebody above both.
- **The same person twice:** `len(wanted)` is 1, and the answer is their direct manager.
- **Somebody isn't in the chart**, or is the boss: the number is never reached, and the result is `None`.
- `manager is None` is checked, and not `not manager`, in case 0 is a number.

## Other approaches

- **Two paths:** write down the way from the boss to each person. The last common node that is above both is the answer. O(n), and easy to explain.
- **Links to the parent:** store everyone's manager in a dictionary, and walk up from both. Good for many questions about the same chart.
- **If the numbers were sorted as in a search tree**, one walk from the top would do.
