## Idea

A territory is a connected area of empty points. Walk through it from one of its points, and note which colours lie at its border. If it is exactly one colour, the territory belongs to that player.

## How the code works

1. `territory` refuses points outside the board. For a stone, there is no territory.
2. `walk` returns the points of the territory and the colours that were met.
3. From an empty point, it goes on in four directions. At a stone, it notes the colour and stops.
4. With exactly one colour, that player is the owner. With both or none, nobody is.
5. `territories` goes over the whole board, and skips the points that already belong to a known territory.

## Why it is correct

The walk crosses only empty points and stops at stones. So it reaches all the points that are connected with the first one, and no others. Every stone at the border is next to one of these points, so its colour is noted.

## Complexity

- **Time:** exponential in the worst case, because `visited_coords` holds only the current path. An empty board of 5 by 5 points takes many seconds. With one shared set, it would be O(p) for p points.
- **Space:** O(p²) or more, because the lists are copied at each step.

## Edge cases and easy mistakes

- **No stones on the board:** the area has no owner.
- **Coordinates are `(x, y)`,** but the board is read as `board[y][x]`.
- **Diagonal neighbours** aren't connected.
- **Share the set of visited points** between all the branches. Finding a point again on another way adds nothing new. This is the main thing to improve here.

## Other approaches

- **A stack and two sets**, one for the points and one for the colours: take a point, look at its four neighbours, and add the new empty ones. O(p), short, and the version to write yourself.
- **Union-find:** join neighbouring empty points, and collect the colours per group. More code, with no gain for a single board.
