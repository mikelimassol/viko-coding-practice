## Idea

Read the text once and store the numbers twice: by rows and by columns. Then each question is just a lookup.

## How the code works

1. The text is split into lines, every line into numbers, and these are turned into `int`.
2. `zip(*self.rows)` hands all the rows to `zip`, which returns the first numbers of all rows, then the second, and so on. These are the columns.
3. `row` and `column` return the stored list. They subtract 1, because the caller counts from 1.

## Why it is correct

`split()` without an argument separates at any number of spaces, so numbers of any length are read correctly. All rows have the same length, so `zip` leaves nothing out.

## Complexity

- **Time:** O(r · c) for reading a matrix with r rows and c columns, and O(1) for each question.
- **Space:** O(r · c), stored twice.

## Edge cases and easy mistakes

- **Counting from 1:** without subtracting, the last row gives an error, and the others are wrong.
- **Index 0** would give the last row, because of `-1`.
- **`zip` gives tuples**, so they are turned into lists.
- **The stored lists are returned themselves.** A caller who changes one also changes the matrix. Return a copy if that matters.
- **Characters instead of numbers:** indexing the lines directly works only for numbers with one digit.

## Other approaches

- **Store only the rows**, and build a column when asked: `[row[index - 1] for row in self.rows]`. Half the memory, and better if columns are rarely needed.
- **NumPy:** `array[:, index - 1]`, for real calculations with large matrices.
