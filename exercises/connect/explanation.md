## Idea

A player has won if their pieces form a connected path between their two sides. So start at each of their pieces on the first side, go on to neighbours of the same colour, and see whether the opposite side can be reached.

## How the code works

1. `make_board` removes the spaces, which only make the board look slanted.
2. `DIRECTIONS` lists the six neighbours of a field on this board.
3. `walk_board` gives up on a field that is outside, has another colour or is already on the path. If it lies on the far side, the player has won.
4. Otherwise it tries all six neighbours, with the current field added to the path.
5. `check_player_is_winner` starts from every field on the player's first side: the left column for X, the top row for O.

## Why it is correct

The search moves only over fields of one colour that touch each other. If it reaches the other side, these fields form a connection. If there is one, the search finds it, because it tries every way on from each field. Both players can't win at once, so the order of the two checks doesn't matter.

## Complexity

- **Time:** exponential in the worst case. `visited` holds only the current path, so the same field is searched again on every other path. A block of 25 X that doesn't reach the far side already takes many seconds. With one shared set of visited fields, it would be O(f) for f fields.
- **Space:** O(f²), because the path is copied at each step.

## Edge cases and easy mistakes

- **Six neighbours, not four or eight:** after removing the spaces, the two diagonals that count are up-right and down-left.
- **A board with one field** is won by whoever has it.
- **Use one set for the whole search.** A field from which the far side can't be reached is useless for every other path too, so it never needs a second visit. This is the main thing to improve here.

## Other approaches

- **Search with a stack or queue** and a set: put all the pieces of the first side on it at once, and take fields until the far side appears. O(f), and the version to write yourself.
- **Union-find:** join neighbours of the same colour, and add one extra node per side. It can tell after every move whether somebody has won.
