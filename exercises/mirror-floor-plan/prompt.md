An architect designs a museum. From the entrance hall, visitors can go through a door on the left or one on the right into the next hall, where there are again at most two doors, and so on. No two ways lead to the same hall.

The museum is going to be built on the other side of the street, so the plan has to be **mirrored**: what was behind the left door is now behind the right one, and the other way round. But in some halls the walls can't be changed, so their doors have to stay where they are.

## Your task

`entrance` is the first hall of the plan, and the value of each node is the number of a hall. `kept` lists the halls that **keep their left and right side**. Swap the sides in all the other halls, and return the entrance of the changed plan.

- Only the doors **of the hall itself** are kept. The halls behind them are still mirrored, unless they are in `kept` too.
- `kept` is in no particular order and may have numbers of halls that aren't in the plan. Ignore those.
- An empty plan is `None`.
