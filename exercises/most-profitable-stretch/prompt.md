A food truck was on the road for a whole season. On some days it made money, and on others it lost some. The owners want to print a poster about their most successful time, "from day ... to day ...".

## Your task

`results` lists how much money the truck made each day, and a negative number is a loss. The first entry is **day 1**. Find the stretch of days in a row that made the **most money in total**, and return its first and last day as `[first, last]`.

- A stretch has at least **one day**, even if every day made a loss.
- If several stretches made the most, return the **shortest** one. If there is still a choice, return the one that comes **first**.
