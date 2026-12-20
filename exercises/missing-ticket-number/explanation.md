## Idea

A number that is XORed in twice cancels out. XOR all the sold numbers with all the returned ones, and only the two missing numbers are left, mixed together. A bit in which they differ then splits all the numbers into two groups, with one missing number in each.

## How the code works

1. `sold` is the range of all the numbers: two more than were handed in.
2. `both` becomes the XOR of the two missing numbers.
3. `both & -both` keeps only its lowest bit that is set.
4. The second pass XORs only the numbers that have this bit. What remains is one of the missing numbers.
5. `one ^ both` is the other.

## Why it is correct

Each ticket that was handed in appears once in `sold` and once in `tickets`, so it cancels out, whatever the order. The two missing numbers are different, so `both` isn't 0 and has at least one bit set. In that bit, one of them has a 1 and the other a 0. So they fall into different groups. In each group all the other numbers still cancel out in pairs.

## Complexity

- **Time:** O(n), with two passes over both lists.
- **Space:** O(1), because `range` doesn't store its numbers.

## Edge cases and easy mistakes

- **The length of the range** is `len(tickets) + 2`. Taking the lowest and highest ticket instead fails when the first or the last one is missing.
- **No tickets handed in:** the two missing ones are `first` and `first + 1`.
- **The order of the result:** the group with the bit may hold the higher or the lower number, so sort.

## Other approaches

- **Sums:** the sum and the sum of the squares of the missing numbers give a quadratic equation. Also O(1) space, but with large numbers and a square root.
- **Split at the average:** the sum of the missing numbers gives their average, with one of them below it and one above. Add up the tickets up to the average, and the missing one below follows. Very neat, without any bits.
- **A set:** `set(sold) - set(tickets)`. One line and O(n) space. In real code this is the best choice.
