## Idea

Two computers that can already reach each other are in the same group. A cable inside a group is redundant. A cable between two groups joins them into one. Union-find does both very fast: every group has one computer at the top, and you compare the tops.

## How the code works

1. At first, each computer is its own group, so `above[i]` is `i`.
2. `top` follows the pointers up to the top. On the way, it makes each computer point two steps up.
3. For every cable, compare the tops of both ends. If they are the same, the position is added to the result.
4. Otherwise the smaller group is put under the top of the larger one, and the sizes are added up.

## Why it is correct

After each cable, two computers have the same top exactly when they are connected. That is true at the start. A redundant cable changes no connection, and any other cable joins exactly the two groups that it connects. So the comparison always gives the right answer for the cables laid so far.

## Complexity

- **Time:** nearly O(n + m) for n computers and m cables. Shorter ways and joining by size keep every walk to the top extremely short.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A cable from a computer to itself** has the same top at both ends, so it is redundant without a special case.
- **Join the tops,** not the computers themselves. `above[a] = b` would break the groups.
- **Without joining by size or shortening**, long chains can form, and it gets slow.
- **All redundant cables** are wanted, not only the first or the last.

## Other approaches

- **Search for a way before each cable**, with a breadth-first search: O(m · (n + m)), easy but slow.
- **A number for each group:** when two groups join, give all the computers of the smaller one the new number. O(n log n) in total, with simple lookups.
