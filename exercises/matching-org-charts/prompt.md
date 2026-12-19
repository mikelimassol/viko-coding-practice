A company draws a new organisation chart every year. Every manager has at most two people reporting directly to them, one on the left side of the chart and one on the right. The office wants to know how much has changed since last year.

## Your task

`old` and `new` are the tops of the two charts, and the value of each node is a **job code**, so the same value can be in a chart many times. Lay one chart on top of the other, boss on boss, and return the **number of positions that don't match**. A position doesn't match if

- it is in **only one** of the charts, or
- it is in both, but with **different jobs**.

Below a position that doesn't match, other positions may still match. An empty chart is `None`. If the charts are the same, the result is 0.
