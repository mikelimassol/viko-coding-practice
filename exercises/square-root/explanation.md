## Idea

The solution simply counts up: try 0, 1, 2 and so on until a number squared gives the input. It is easy to read, but a binary search needs far fewer steps, and that is the version worth practising.

## How the code works

1. `n` starts at 0.
2. While `n ** 2` is not the number, add 1.
3. Return `n`.

## Why it is correct

Squares only grow as `n` grows. If the number is a perfect square, the loop reaches its root, and no smaller `n` can have the same square. The exercise promises a perfect square, so the loop ends.

## Complexity

- **Time:** O(√x) for the number x: the loop runs once for each number up to the root.
- **Space:** O(1).

A binary search takes O(log x) steps instead.

## Edge cases and easy mistakes

- **Not a perfect square:** this loop would never end, because it only checks for equality. Using `while (n + 1) ** 2 <= number` stops and gives the root rounded down.
- `0` and `1` are their own roots. A binary search must handle them too, so let the range include both.
- `int(math.sqrt(x))` goes through a float, and can be wrong for very large numbers.

## Other approaches

- **Binary search:** search from 0 to the number. If `middle * middle` is too large, go left, otherwise go right. O(log x), and the usual interview answer.
- **Newton's method:** start with a guess `g` and repeat `g = (g + x // g) // 2` until it stops falling. Very few steps, even for huge numbers.
- **`math.isqrt`:** exact and fast for whole numbers of any size. Use it in real code, but write the search yourself when practising.
