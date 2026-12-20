## Idea

Solve it in two steps. First find the lowest depth with which a crossing is possible. Then forget the depths, and look for the shortest way over the squares that aren't deeper than that.

## How the code works

1. `safest_depth` keeps a heap with `(deepest so far, row, column)`, and starts with the whole first column.
2. It always goes on with the square that has the lowest value. A neighbour gets the larger of this value and its own depth.
3. The first square of the last column that is taken gives the depth.
4. `shortest_crossing` is a breadth-first search, round by round, over the squares that are allowed.
5. The first round that contains a square of the last column gives the number of squares.

## Why it is correct

The value of a way never falls when it gets longer. So when a square is taken from the heap, no other way that is still waiting could reach it with a lower value. That is Dijkstra's algorithm, with the maximum in place of the sum.

With the depth fixed, all allowed squares are equally good, and the search by rounds finds the fewest.

## Complexity

- **Time:** O(s log s) for s squares.
- **Space:** O(s).

## Edge cases and easy mistakes

- **One search for both** is a trap: the way with the lowest value to a square in the middle may be long, although a short one would be just as good in the end, because deeper water comes later anyway.
- **The first square counts**, for the depth and for the number.
- **One column:** the shallowest square is the answer, with 1 square.
- **Squares with the same depth** are allowed, so it is `<=`.

## Other approaches

- **Binary search for the depth:** test with a simple search whether a crossing is possible. O(s log s), and easy to explain.
- **Union-find:** add the squares from shallow to deep until both sides are connected.
- **A heap with `(depth, squares)`** fails for the reason above.
