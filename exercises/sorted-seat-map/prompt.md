A theatre sells its seats online. The first row is the one furthest from the stage. Seats get dearer towards the stage, and towards the middle of the theatre, which is on the right of the map. Two seats next to each other may also cost the same.

## Your task

`prices` holds the price of each seat, row by row. Prices **never go down** from left to right in a row, or from one row to the next in the same column.

Each customer is `[budget, rows]`: the most they want to pay, and how close to the stage they want to sit. Only the **first `rows` rows** will do. For every customer, return **how many seats they can choose from**, in the order of `customers`.

- A seat that costs exactly the budget counts.
- Customers only look. No seat is taken, so they don't affect each other.
