## Idea

For every empty square, count the flowers in the three rows around it. A slice of each row covers the neighbours, so there is no need to list all eight.

## How the code works

1. An empty garden gives an empty list. `verify_board` checks that all the rows have the same length and only known characters.
2. Squares with a flower stay as they are.
3. `low` and `high` are the borders of the slice: one column to the left and one to the right, as far as they exist.
4. The flowers are counted in the same row, and in the rows above and below if there are any.
5. If the number isn't 0, it is written into the square.

## Why it is correct

The neighbours of a square are exactly the squares in these three slices, apart from the square itself. That one is empty, so it adds nothing. The counts are always read from `garden`, and written to `board`, so no number that has been written disturbs a later count.

## Complexity

- **Time:** O(rows · columns), with at most nine squares looked at for each.
- **Space:** O(rows · columns).

## Edge cases and easy mistakes

- **0 is written as a space.**
- **A negative start** of a slice would count from the end, hence `max(..., 0)`. An end that is too large does no harm in Python.
- **Rows of different lengths** and unknown characters raise a `ValueError`.
- **A garden with empty rows** comes back unchanged.

## Other approaches

- **Start from the flowers:** for each flower, add 1 to its eight neighbours. Less work if there are few flowers.
- **A border of empty squares** around the garden: no checks for the edges are needed.
- **A set of the flower positions:** count how many of the eight neighbours are in it. Positions outside are simply never there.
