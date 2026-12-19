In a comic, a gang of raccoons plans the perfect heist: one night, one street, and a full biscuit tin in every house. But raccoons are messy. After a visit, the crumbs lead straight to the houses on both sides, and the dogs there stay awake until morning.

## Your task

`amounts` lists how many biscuits there are in each house, in the order in which the houses stand. Return the **highest number of biscuits** that they can get if they **never visit two houses next to each other**.

- If `circle` is `False`, the houses stand in a row.
- If `circle` is `True`, the street goes round in a circle, so the last house is also **next to the first one**.
- A single house has no neighbours, not even in a circle.
- Without houses, the total is 0.
