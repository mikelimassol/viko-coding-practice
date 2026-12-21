## Idea

Add one kind of coin after the other. For each total, decide how many coins of the new kind are in it. The rest has to come from the kinds before, and those numbers are known.

## How the code works

1. `ways[t]` is the number of ways to make the total `t` with the kinds so far. Without any coins, only 0 can be made.
2. For each kind, a new list is built.
3. For each total, the function adds up `ways[total - used * value]` for every possible number of coins `used`.
4. `most` gives the limit: the coins in the till, and the coins that fit into the total.

## Why it is correct

A way is fixed by how many coins of each kind are used. Grouping the ways by the number of coins of the last kind puts each one into exactly one group. The size of a group is the number of ways for the rest without this kind. The order of the coins plays no part, because the kinds are always added in the same order.

## Complexity

- **Time:** O(k · a · c) for k kinds, an amount a and up to c coins of a kind that fit.
- **Space:** O(a).

## Edge cases and easy mistakes

- **The new list must read the old one.** Changing `ways` in place would use the same coins more than once.
- **An amount of 0** has one way.
- **Loops in the other order**, totals outside and coins inside, would count 1 + 2 and 2 + 1 separately.
- **`+ 1` in `most`:** using none is a choice as well.

## Other approaches

- **A sliding sum:** for each remainder, `new[t] = new[t - value] + old[t]`, minus the entry that falls out because of the limit. O(k · a), whatever the number of coins.
- **Without a limit on the coins**, changing the list in place from low to high totals is enough. That is the well-known version.
- **Recursion over the kinds with `cache`:** the same numbers from the top down.
