## Idea

Walk along the spiral and write down the numbers. The directions always follow each other in the same order, and the lengths of the straight parts are known in advance.

## How the code works

1. The grid is filled with zeros. The walk starts just left of the first square.
2. `digital` and `disco` hold the change in row and column for the four directions: right, down, left, up.
3. A spiral has `2 * size - 1` straight parts. The length of part `edx` is `(2 * size - edx) // 2`.
4. For each step, move on, write the number, and count up.

## Why it is correct

The first part has `size` squares. After it, two parts each have `size - 1` squares, then two have `size - 2`, down to 1. The formula gives exactly these lengths: for a size of 3, they are 3, 2, 2, 1, 1. The sum is `size * size`, so every square is filled once.

## Complexity

- **Time:** O(n²) for a size of n.
- **Space:** O(n²) for the result.

## Edge cases and easy mistakes

- **A size of 0** gives an empty list: there are no parts to walk.
- **Starting at column -1**, because the first step moves before it writes.
- **`[[0] * size] * size`** would be the same row several times. Each row needs its own list.
- **A size of 1** has one part with one square.

## Other approaches

- **Turn when blocked:** go on until the next square is outside or already filled, then change the direction. No formula is needed, so this is the easiest version to write without a mistake.
- **Ring by ring:** four loops for the sides, and four borders that move inwards. Often used to read a given matrix in a spiral.
- **Build it from the inside:** turn the grid by 90 degrees again and again, and add a row. Short, and fun to work out.
