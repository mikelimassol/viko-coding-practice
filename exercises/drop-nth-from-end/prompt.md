An office printer keeps its waiting jobs in a linked list. New jobs join at the end. When somebody sends a document by mistake, they know how many jobs ago that was, counted back from the newest.

## Your task

`jobs` is the first node of the list, and the value of each node is a job number. Remove the **`n`-th job from the end**, where the last job is number 1, and return the first node of the list that is left.

- If there are fewer than `n` jobs, nothing is removed.
- An empty list is `None`, also when you return one.
