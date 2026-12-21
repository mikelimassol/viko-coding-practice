## Idea

Decide where the first piece ends, then solve the same task for the rest. A piece is only used if it reads the same from both sides.

## How the code works

1. `cut(start)` finds all the ways to cut the beads from `start` on.
2. If nothing is left, the pieces so far are one complete way, and a copy is stored.
3. Otherwise it tries every end that gives at least `shortest` beads.
4. If the piece equals its reverse, it is added, the rest is cut, and the piece is taken back.

## Why it is correct

Every way to cut the string has a first piece, then a second one, and so on. The function tries every possible end at each of these steps, so it builds each way exactly once.

Shorter pieces are tried first. A shorter piece from the same start is the beginning of a longer one, so it comes first in Python's order. So the result is sorted without any extra work.

## Complexity

- **Time:** O(2^n · n) in the worst case, such as a string of equal beads, where every cut is allowed.
- **Space:** O(n) besides the result.

## Edge cases and easy mistakes

- **A rest that is too short** isn't a piece. The range is then empty, and this way is given up without a result.
- **Store a copy** with `pieces[:]`.
- **`len(beads) + 1`:** the last piece has to be able to reach the end.
- **The whole string** counts as a way, if it is a mirror itself.

## Other approaches

- **Work out first which pieces are mirrors:** a table for all starts and ends in O(n²). Then every check is a lookup. Worth it for long strings with many ways.
- **Store the ways for each start** with `cache`: the rest after a cut is only solved once. Good when the same rests come up often.
- **If only the number of ways matters**, count them with dynamic programming in O(n²).
