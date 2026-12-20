## Idea

Count the moves of both players, and look for a line of three for each. Nearly all rules about impossible boards can be told from these four facts.

## How the code works

1. `check_if_won` looks at the rows, the columns and both diagonals for one player.
2. X begins, so X has as many moves as O, or one more. Anything else is an error.
3. If both have a line, somebody played on after the end.
4. If X has won, the last move was by X, so X must have one move more. If O has won, the numbers must be equal.
5. Without a winner, a full board is a draw, and any other board is still ongoing.

## Why it is correct

The players take turns, so the numbers of moves say whose move was the last. The game ends with the first line. So the winner must have made the last move, and the other player can't have a line. These checks find all the boards that can't be reached.

## Complexity

- **Time:** O(1), because the board always has nine squares.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Two lines at once** are possible for X with the ninth move. That is a normal win.
- **A full board with a winner** is a win and not a draw, so the winner is checked first.
- **The order of the checks** decides which message appears.
- **An empty board** is ongoing.

## Other approaches

- **List all eight lines first:** three rows, the columns from `zip(*board)`, and two diagonals. Then `"XXX" in lines` is enough. Much shorter than the loops.
- **Bits:** one number per player with nine bits, compared with the eight winning patterns. Fast, as used in programs that search through many games.
