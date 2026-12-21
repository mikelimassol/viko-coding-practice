## Idea

A square is fixed by one side. Every other post with the same `x` gives a possible vertical side, and so the size. Then there are only two squares, one to the left and one to the right, and for each, two corners have to be looked up.

## How the code works

1. `_posts` stores for each `x` the set of all `y` with a post.
2. `add_post` and `remove_post` change this set. Both do nothing if there is nothing to change.
3. `count_plots` goes through the posts with the same `x`. The distance is the length of the side.
4. For both directions, it checks whether the column at that distance has posts at `y` and at `other_y`.

## Why it is correct

Every plot with a corner at `(x, y)` has exactly one other corner with the same `x`. So each plot is found once only, through that corner. The side and the direction then fix the other two corners, and the plot counts if both have a post.

## Complexity

- **Time:** O(1) to add or remove, and O(p) to count, with p posts that have the same `x`.
- **Space:** O(n) for the posts added.

## Edge cases and easy mistakes

- **A side of 0:** the point itself may have a post. It must be skipped, or it counts as a tiny plot.
- **`get` instead of `[...]`** when reading: a `defaultdict` would otherwise create an entry for each column that is asked about.
- **`discard` instead of `remove`**, because the post may not exist.
- **The point itself needs no post.**
- **Adding a post twice** changes nothing, because it is a set. With a counter, the result would be different.

## Other approaches

- **Go through the diagonal corners:** every post with the same distance in `x` and in `y` can be the opposite corner. It has to look at all the posts, but needs only one set of points.
- **Choose rows or columns**, whichever has fewer posts: store both, and go through the smaller one. Good if many posts stand in one line.
