A hospital wants to build a landing pad for helicopters on its roof. The pad has to be a square, as large as possible, and there must not be any chimneys or air vents on it.

## Your task

Each string of `roof` is one row of the roof: `.` is a free spot, and `#` is a spot with something on it. Find the **largest square area** with only free spots, and return it as `[row, column, side]`: where its top left corner is, and how many spots long a side is.

- Rows and columns are counted from 0.
- If there are several of the largest size, take the one whose top left corner is **in the highest row**, and in that row the one **furthest to the left**.
- If there is no free spot at all, return `None`.
