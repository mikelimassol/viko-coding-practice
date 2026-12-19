An online shop stores the prices of its items in a tree. At each node, lower prices are in the left part, and the same or higher prices are in the right part. On the search page, visitors jump to a place in the list of items, sorted from cheap to expensive.

## Your task

`prices` is the root of the tree, and `ranks` holds the places that visitors ask for. For each rank `k`, find the price of the **`k`-th cheapest item**, where the cheapest one has rank 1. Return the prices in the order of `ranks`.

- Items with the same price are counted separately.
- If there are fewer than `k` items, the result for that rank is `None`.
- An empty tree is `None`.
