A shop assistant has to give back some change and looks into the till. There are only so many coins of each kind, but there may still be several ways to do it.

## Your task

Each pair `[value, count]` in `coins` means that there are `count` coins of that value in the till. Return **in how many ways** the assistant can give back exactly `amount`.

- Only the number of coins of each kind matters. The order doesn't, so 1+2 and 2+1 are the **same way**.
- The till can't give more coins of a kind than it has.
- All values are different.
- An amount of 0 can be given in one way: no coins at all.
