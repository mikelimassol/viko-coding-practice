## Idea

A rectangle is fixed by its four corners, and each corner is a `+`. So find all the `+`, take every group of four that forms a rectangle, and check that the sides are drawn.

## How the code works

1. `search_corners` lists the positions of all `+`.
2. `combinations` gives every group of four corners.
3. `possible_rect` works out the middle of the four. In a rectangle, all the corners are equally far from it, in rows and in columns.
4. `validate_rect` finds for every corner its neighbours in the same row and column. `path` checks that the side consists only of `-` and `+`, or of `|` and `+`.
5. Every group that passes is counted.

## Why it is correct

Four different points with the same distance from their middle, in both directions, are the corners of a rectangle with straight sides. Each rectangle has one such group, so it is counted once. The sides are complete if each character fits.

## Complexity

- **Time:** O(c⁴) for c corners. That is fine for small drawings, and very slow with a hundred corners.
- **Space:** O(c⁴), because all the groups are put into a list first.

## Edge cases and easy mistakes

- **A `+` on a side** is part of the line, so it is allowed there.
- **Rectangles inside others**, and those that share sides, all count.
- **Missing lines:** four corners alone aren't enough.
- **An empty drawing** has none.

## Other approaches

- **Start from the top side:** take two corners in the same row with a complete line between them. Then go down both columns as long as both have a `|` or a `+`. Each row where both have a `+` and a complete line in between is one more rectangle. Much faster and shorter, and the version to write yourself.
- **Pairs of opposite corners:** top left and bottom right decide everything. Look up the other two in a set. O(c²) pairs.
