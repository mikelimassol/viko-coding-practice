## Idea

There are far fewer palindromes than products. So create the palindromes in order, and test each one for two factors in the range. The first that has some is the answer.

## How the code works

1. `palindromes` gives all the palindromes between the square of the smallest and that of the largest factor. They rise for `smallest` and fall for `largest`.
2. It takes the left half of the number, counts it up or down, and adds its mirror image. For an odd number of digits, the middle digit isn't repeated.
3. For each palindrome, all factors in the range are tried. The other factor has to be in the range as well.
4. The first palindrome with at least one pair ends the search. If there is none, the result is `(None, [])`.

## Why it is correct

A palindrome is fixed by its left half, and a larger half gives a larger number. So for a given number of digits, they come out in order, and the lengths are in order too. The first one with factors is therefore the smallest or the largest.

## Complexity

- **Time:** O(p · r) for p palindromes that are tested and r numbers in the range. The search usually ends early.
- **Space:** O(1), apart from the pairs.

## Edge cases and easy mistakes

- **The smallest factor above the largest** raises a `ValueError`.
- **No palindrome in the range** isn't an error.
- **Pairs come up in both orders** in this solution, as `(1, 9)` and `(9, 1)`. The tests accept that. To get each pair once, keep only those with `a <= b`.
- **All pairs** are wanted, not only the first.

## Other approaches

- **Go through all pairs of factors:** for `largest` from the top down, and stop a row as soon as the product is below the best. Compare `str(n) == str(n)[::-1]`. Much shorter, and fast enough with this limit. The version to write first.
- **All products in a dictionary**, with their pairs: simple, but it needs a lot of memory for large ranges.
