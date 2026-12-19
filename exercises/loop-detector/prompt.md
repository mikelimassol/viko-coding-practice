The routes of a driverless bus are stored as linked lists: each stop points to the next one. A route should have an end. Because of a mistake, some routes lead back to an earlier stop, and the bus drives in circles forever.

## Your task

`route` is the first stop. If the route never ends, return `[position, length]`:

- `position` is the **position of the first stop that the bus reaches again**, counted from 0;
- `length` is the **number of stops in the loop**.

If the route ends, return `None`. An empty route is `None` too, and it has no loop.

Different stops may have the **same number**, so the same number twice does not mean that the bus is back.

Can you do it without remembering every stop?
