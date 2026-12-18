A gift shop runs a "pick any two" offer: choose two items, and spend as much of your voucher as you can. The shop keeps its price list sorted from cheapest to most expensive.

## Your task

Given the sorted `prices` and a `budget`, return the prices of the two items with the **highest total that is not over the budget**, as `[cheaper, dearer]`.

- The two items must be different items, but they may have the same price if the list contains it twice.
- If several pairs reach the same total, return the pair with the cheapest item.
- If no two items fit the budget, return an empty list.
