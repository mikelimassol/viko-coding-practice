A town wants fast internet in all its public buildings. Some of them are already joined by cables. For the rest, the town has collected offers from building companies.

## Your task

The buildings are numbered from 0 to `buildings - 1`.

- Each pair `[a, b]` in `existing` is a cable that is already there, and costs nothing.
- Each offer `[a, b, cost]` in `offers` is a new cable between `a` and `b` at that price.

Data can go through a cable in both directions, and through any number of buildings. Return the **lowest total cost** of new cables with which **all buildings are connected** with each other.

- If no new cables are needed, return 0.
- If it isn't possible, even with all offers, return `None`.
- There may be several offers for the same two buildings.
