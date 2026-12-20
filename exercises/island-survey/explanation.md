## Idea

Put all the land squares into a set. Take any one of them and walk over its whole island, removing the squares on the way. Each time you have to start again, it is a new island.

## How the code works

1. `land` holds the positions of all the land squares.
2. While there are any left, take one out and put it on the list `to_visit`.
3. Take a square from the list and add 1 to the area. Every neighbour that is still in `land` is removed there and put on the list.
4. When the list is empty, the island is complete. Update the count and the largest area.

## Why it is correct

A square is removed at the moment it is found, so it is counted once only. The walk goes on as long as any square has a neighbour left, so it gets the whole island. Squares of other islands don't touch it, and stay in `land` for later.

## Complexity

- **Time:** O(rows · columns).
- **Space:** O(rows · columns).

## Edge cases and easy mistakes

- **Remove the square when it is found**, not when it is visited. Otherwise, it can get onto the list several times.
- **The edge of the grid** needs no check: positions outside are never in the set.
- **Recursion** would fail for long, winding islands, because Python allows only about 1,000 nested calls.
- **No land** gives `[0, 0]`.

## Other approaches

- **A queue instead of a list:** it spreads in rings instead of going deep. The result is the same.
- **Mark the squares in the grid itself:** saves the set, but changes the input, and strings would have to be turned into lists first.
- **Union-find:** useful when land is added step by step and the number of islands is asked each time.
