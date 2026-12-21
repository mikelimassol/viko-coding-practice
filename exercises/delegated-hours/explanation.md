## Idea

A group can contain groups, so use recursion. Pass down how often an hour counts at the current depth, and raise it by one for every group with at least two things in it.

## How the code works

1. `hours` gets a group and the number `times`.
2. A task adds its hours multiplied by `times`.
3. A group is handled by the same function. `times` goes up by one only if it has more than one item. `len(item) > 1` is `True` or `False`, which counts as 1 or 0.
4. The plan itself starts with 1, because it isn't a group.

## Why it is correct

When a task is reached, `times` is 1 plus the number of groups around it that have at least two things in them. That is exactly how often its hours count. Every task is reached once, through the only way that leads to it.

## Complexity

- **Time:** O(n) for n tasks and groups.
- **Space:** O(d) for groups nested d deep.

## Edge cases and easy mistakes

- **The plan itself** never adds anything, even when it has many items.
- **An empty group** counts as one of the things in its group. So `[[], 5]` has two things in it.
- **A group with one group in it** adds nothing, but the inner group may.
- **Add to `times`, don't multiply:** each group counts an hour once more.

## Other approaches

- **A stack of `(group, times)`:** no recursion, and no limit on the depth. The order doesn't matter, because it is only a sum.
- **Level by level** with a queue: just as good.
- **Return the hours and the plain sum** from the bottom up: a group of two or more adds the plain sum once more. No `times` has to be passed down.
