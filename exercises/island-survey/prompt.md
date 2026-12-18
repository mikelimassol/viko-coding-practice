A survey drone has photographed a stretch of sea and turned the photo into a grid. Each string is one row, where `#` is land and `.` is water.

## Your task

Return `[count, largest]`: how many **islands** the grid contains, and how many squares the largest one covers.

- Land squares belong to the same island if they touch along a side. Touching at a corner does not count.
- Everything outside the grid is water.
- If there is no land, return `[0, 0]`.
