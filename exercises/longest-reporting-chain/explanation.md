## Idea

Every chain has one highest person, with one part going down on each side. The longest chain through a person is the number of levels on the left plus the number on the right, plus the person. So work out the levels from the bottom up, and note the longest chain on the way.

## How the code works

1. `levels` returns how many levels the part below a node has, the node included.
2. It first asks both sides.
3. `left + 1 + right` is the longest chain with this person at the top, and is compared with `longest`.
4. For the person above, only the deeper side counts, so it returns `1 + max(left, right)`.

## Why it is correct

A message that goes up and down again never comes back to the same person, so it has exactly one highest point. From there it goes down at most once on each side, at best to the deepest level. Every person is tried as the highest point, so the longest chain is found.

## Complexity

- **Time:** O(n), with each person visited once.
- **Space:** O(d) for a chart of depth d.

## Edge cases and easy mistakes

- **The longest chain may not include the boss**, if one side of the chart is very deep and wide. Adding up the two sides of the boss only isn't enough.
- **People are counted, not steps.** The number of steps is one less.
- **One person** gives 1, and an empty chart gives 0.
- **Calling a separate function for the depth** at each node makes it O(n²) for deep charts.

## Other approaches

- **Two searches:** treat the chart as a network, go from anybody to the person furthest away, and from there to the furthest again. O(n), and it works for any tree, but the links upwards have to be built first.
- **Return both values**, the depth and the longest chain, instead of changing a variable from inside.
