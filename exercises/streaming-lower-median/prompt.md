A delivery company shows its customers a typical delivery time. The average is misleading, because a single very late parcel changes it a lot. So the company uses the median: the time in the middle when all of them are in order. New times come in all day.

## Your task

Write the class `StreamingLowerMedian`. It starts without any times.

| Method | What it does |
|---|---|
| `add(minutes)` | Records a delivery time |
| `median()` | Returns the median of all times so far, or `None` if there are none |

- With an even number of times, two are in the middle. Return the **lower of the two**, not their average, so that the result is always a time that really happened.
- Equal times all count.

Both methods are called all the time, in any order.
