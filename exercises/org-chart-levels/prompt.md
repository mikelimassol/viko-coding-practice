In a company, every manager has at most two people reporting directly to them, one on the left side of the chart and one on the right. The office wants to print the chart level by level.

## Your task

`boss` is the top of the chart. The value of each node is an employee number, or `0` if the position is **vacant**. Return a list with **one list per level**, from the top down, with the employee numbers on that level from left to right.

- A vacant position is left out, but the people below it still belong to the chart.
- A level where every position is vacant gives an empty list.
- An empty chart is `None`, and has no levels.
