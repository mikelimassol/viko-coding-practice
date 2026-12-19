A valley lies between a river on its **left** edge and a canal on its **right** edge. High walls close it off at the top and at the bottom. Engineers want to know where the rain goes that falls on the land in between.

## Your task

`heights` is a map of the valley, with one list of heights per row. Rain runs from a square to the squares above, below, left and right of it, if they are **at the same height or lower**, and on from there in every possible direction. From a square in the **first column**, it runs into the river, and from one in the **last column** into the canal.

Return how many squares there are of each kind, as `[river, canal, both, neither]`:

- `river` and `canal` count the squares from which rain can get to **only** that one;
- `both` counts those from which it can get to both of them;
- `neither` counts those from which it gets to neither, because it ends up in a hole.

If there is only one column, it is next to both the river and the canal.
