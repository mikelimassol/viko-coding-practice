## Idea

To give an amount, some coin must be the last one. Without it, the rest is a smaller amount. So work out the fewest coins for every amount from 0 up, and use the smaller results for the larger ones.

## How the code works

1. `min_coins_required[a]` is the fewest coins for the amount `a`. It starts with 0 for nothing, and a huge number for all the others.
2. For each amount, every coin that fits is tried as the last one: the result for the rest, plus 1.
3. `last_coin` stores which amount was left for the best choice.
4. If the target still has the huge number, it can't be made.
5. Otherwise the coins are read by following `last_coin` back to 0.

## Why it is correct

The best way to make an amount without its last coin must be a best way to make the rest. If there were a better one, using it would improve the whole. All the rests are smaller, so their results are already known. Trying every coin therefore gives the best.

## Complexity

- **Time:** O(a · c) for an amount a and c different coins.
- **Space:** O(a).

## Edge cases and easy mistakes

- **Always taking the largest coin is wrong:** for 6 with the coins 1, 3 and 4, it gives 4 + 1 + 1, but 3 + 3 is better.
- **A target of 0** needs no coins.
- **A negative target** and **one that can't be made** raise different errors.
- **The order of the coins:** the tests expect them from low to high. This code gets that from the order in which the coins are tried, and sorting the result is safer.

## Other approaches

- **Breadth-first search:** amounts are places, coins are steps, and the first way to the target is the shortest. It often stops early.
- **Recursion with `cache`:** close to the idea, but limited in depth for large amounts.
- **Store whole lists of coins** for each amount: shorter code, and much more memory.
