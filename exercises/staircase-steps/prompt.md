An old tower has a long staircase, and some of its stairs are broken. Visitors want to know in how many ways they can still climb it.

## Your task

The stairs are numbered from 1 at the bottom to `stairs` at the top, and you start on the ground, below stair 1. `sizes` lists how many stairs you can go up in **one step**, and `broken` lists the stairs that nobody may stand on. Return **in how many ways** you can get from the ground to exactly the top stair.

- Two ways are different if they use different stairs, so the order of the steps counts.
- You can step over a broken stair, if the step is big enough.
- If the top can't be reached, or the top stair is broken, return 0.
