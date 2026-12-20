## Idea

A tour only goes up. So if you handle the squares from low to high, the longest tours to all the lower neighbours are known when you get to a square. The best of them, plus one, is its own value.

## How the code works

1. All the squares are listed with their height and sorted.
2. `longest` starts with 1 everywhere, for the tour of just that square.
3. For each square, look at its four neighbours. If one is lower by at most `reach`, the tour to it can be extended to this square.
4. The answer is the highest value on the map.

## Why it is correct

The last step of a tour comes from a lower neighbour. That one was handled earlier, because its height is smaller, so its value is final. The longest tour to a square is the longest to one of these neighbours, plus the square. If there is none, it is 1.

## Complexity

- **Time:** O(s log s) for sorting s squares.
- **Space:** O(s).

## Edge cases and easy mistakes

- **Equal heights** aren't a step up, so it is `< height`.
- **`reach`** limits each step, not the whole tour.
- **Looking for lower neighbours** while going up, or for higher ones while going down: mixing both reads values that aren't finished.
- **The tour can start anywhere**, so the maximum of all squares counts.

## Other approaches

- **Recursion with `cache`:** "longest tour from this square on". O(s), no sorting, and no set of visited squares, because a tour never comes back. Long climbs go beyond Python's limit, though.
- **Remove the squares level by level:** count the lower neighbours of each square, and begin with those that have none. The number of rounds is the answer, in O(s).
- **Search from every square without storing:** exponential.
