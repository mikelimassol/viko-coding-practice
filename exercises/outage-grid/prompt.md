In a data centre, the servers stand in a grid. When a server breaks down, it cuts off the power of its **whole row and its whole column**. But there are fire walls in some places, and no power cut gets past them.

## Your task

Each string of `grid` is one row:

- `.` is a server that works;
- `x` is a server that has broken down;
- `#` is a wall.

From every `x`, the power cut goes **up, down, left and right**, each time until it reaches a wall or the edge of the grid. Return the grid after that, as a list of strings in which every server without power is an `x` too.

- A server that only loses its power doesn't cut off any others. Only those that are an `x` in `grid` do.
- The walls stay as they are.
