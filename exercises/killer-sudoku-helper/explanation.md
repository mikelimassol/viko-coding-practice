## Idea

List all the groups of different digits, and keep those with the right size and the right sum. `itertools.combinations` gives each group once, with its digits in rising order.

## How the code works

1. `possible` lists the numbers that may be used, without those in `exclude`.
2. For a cage of one cell, the answer is the target itself.
3. Otherwise all combinations are tried, and those with the right sum and size are kept.

## Why it is correct

A digit can't appear twice in a cage, and their order doesn't matter. That is just what `combinations` gives. The numbers go in sorted, so the groups come out in sorted order.

## Complexity

- **Time:** O(2^p) for p possible numbers, because groups of every size are built. With only the digits 1 to 9 and the right size, there are at most 126 groups.
- **Space:** O(r) for r results.

## Edge cases and easy mistakes

- **This reference solution has real mistakes, so don't copy it.** It passes Exercism's tests, but the range of its numbers comes from a formula instead of from the rules:
  - `combinations(3, 2, [])` gives nothing, although 1 + 2 fits;
  - `combinations(17, 2, [])` includes 1 and 16, although a digit is at most 9;
  - a cage with one cell ignores `exclude`.
- **Only the digits 1 to 9** are possible in a Sudoku.
- **Return lists**, not the tuples that `combinations` gives.

## Other approaches

- **The direct way, and the one to use:** take the digits 1 to 9 that aren't excluded, go through `combinations(digits, size)`, and keep those whose sum is the target. Two lines, right in all the cases above, and no special case for one cell.
- **Backtracking:** add digits in rising order, and stop when the sum gets too large. Useful practice, but not needed for nine digits.
