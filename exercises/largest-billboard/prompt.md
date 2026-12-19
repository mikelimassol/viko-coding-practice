A row of buildings stands wall to wall along a street. Each one is a metre wide, with a flat front. An advertiser wants to mount one rectangular billboard across the fronts, standing on the ground.

## Your task

Given the `heights` of the buildings from left to right, find the **billboard with the largest area**. Return `[first, last, height]`: the positions of the first and last building it covers, counted from 0, and its height.

- The board can't stick out above any building it covers.
- If several boards have the same area, choose the **widest**. If there is still a tie, choose the one **furthest to the left**.
- If no board is possible, because every height is 0, return `None`.
