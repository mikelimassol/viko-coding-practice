A company plans its projects as lists of tasks. A task is the number of hours it takes. Instead of a task, there can also be a group: a list with tasks and more groups in it, as deep as you like. Somebody has to coordinate each group, and that takes as long as all the work in it.

## Your task

Return how many hours the whole `plan` takes:

- The plan itself isn't a group. An hour directly in it counts **once**.
- For each group around it, an hour counts **once more**.
- But a group with **only one thing** in it, whether a task or another group, needs no coordination, so it adds nothing.

An empty group takes no time, but it is still one of the things in the group around it. An empty plan takes 0 hours.
