## Idea

Try all the orders of the dominoes. For each order, put one after the other, turning a domino when needed, and see whether the chain closes.

## How the code works

1. With no dominoes, the result is an empty chain.
2. `permutations` gives every order.
3. `build_chain` adds a domino if one of its halves fits the end of the chain, turned round if necessary. If it doesn't fit, the chain becomes `None` and stays so.
4. While the chain has only one domino, that one may be turned as well.
5. `reduce` goes through the order. If the chain is complete and its ends are equal, it is returned.

## Why it is correct

If there is a closed chain, its dominoes have some order, and that order is tried. A chain that closes is a circle, so it may begin at any domino. Every domino is in exactly one place in each order, so each is used once.

## Complexity

- **Time:** O(n! · n) for n dominoes in the worst case. Fine for up to about nine.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A single domino** works only if both halves are equal, like `(1, 1)`.
- **Two separate circles**, such as `(1, 1)` and `(2, 2)`, can't be joined, although each number appears an even number of times.
- **Doubles** fit either way round.
- **The ends of the chain** must match too. This is easily forgotten.

## Other approaches

- **Backtracking:** build the chain one domino at a time, and only try those that fit. Wrong starts are given up early, so it is much faster, and it is the version to practise.
- **Think of a network:** numbers are places, and dominoes are the ways between them. A closed chain is a round trip that uses each way once. It exists exactly when every number appears an even number of times and all the dominoes are connected. Hierholzer's algorithm then builds it in O(n).
