A climbing club is planning a training tour on a mountain. The club wants a tour that **only ever goes up**, and with as many stops as possible. But no step may be too high for the beginners.

## Your task

`heights` is a map of the mountain, with one list per row. The tour may start on any square. From a square, it can go to the square above, below, on the left or on the right, if that square is **higher, but by at most `reach` metres**.

Return the **number of squares** on the longest possible tour, with the first and the last one included.
