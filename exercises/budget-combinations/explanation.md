## Idea

Build each combination with prices that never go down. Then every combination can be built in only one way, and nothing is listed twice. If a price no longer fits, stop, because all the later ones are higher.

## How the code works

1. Repeated prices are removed, and the rest is sorted.
2. `extend(first, left)` adds prices from position `first` on. `left` is what is still missing.
3. A price that is too high ends the loop.
4. If the price fits exactly, a copy of the combination is stored. Otherwise the function goes on from the same position, so that the price can be used again.
5. `chosen.pop()` takes the price back before the next one is tried.

## Why it is correct

Every combination has exactly one order from low to high, and the function builds precisely the lists in that order. Each one that adds up to the budget is reached by choosing its prices one after the other. Because lower prices are tried first, the results come out sorted.

## Complexity

- **Time:** it grows with the number of combinations that stay within the budget, which can be exponential.
- **Space:** O(b / p) for a budget b and the lowest price p, besides the result.

## Edge cases and easy mistakes

- **Store a copy.** `found.append(chosen)` would store the same list again and again, and it is empty at the end.
- **`extend(position, ...)`,** not `position + 1`, because a price can be used any number of times.
- **The same price twice** in the input would give every combination twice. The set prevents that.
- **Sorting is needed** for stopping early, not only for the order of the result.

## Other approaches

- **Dynamic programming:** build the lists of combinations for each amount from 0 up. No recursion, but it also builds many that aren't needed.
- **For each price, take it or go on to the next one:** two calls instead of a loop. The same results, and a matter of taste.
- **If only the number were asked**, counting by amount would be much faster than listing.
