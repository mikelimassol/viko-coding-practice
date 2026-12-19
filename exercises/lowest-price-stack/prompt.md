An art dealer keeps paintings in a pile. A new one always goes on top, and only the top one can be taken away without damaging the others. Customers keep asking for the cheapest painting in the pile, and the dealer wants to answer **at once**, however high the pile is.

## Your task

Write the class `LowestPriceStack`. It starts empty.

| Method | What it does |
|---|---|
| `add(name, price)` | Puts a painting on top of the pile |
| `take()` | Removes the top painting and returns its name, or returns `None` if the pile is empty |
| `cheapest()` | Returns the name of the cheapest painting in the pile, or `None` if the pile is empty. It removes nothing |

- If several paintings are the cheapest, `cheapest` returns the one **nearest the top**.
- All three methods are called all the time, in any order.
