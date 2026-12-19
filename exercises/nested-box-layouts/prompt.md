A toy shop sells sets of empty boxes. The boxes stand in a row, and every box can have other boxes inside it, which again stand in a row and can hold more boxes.

The shop draws each layout from the side, with `[` for the left wall of a box and `]` for the right one. So `[[][]][]` is a box with two boxes inside it, and a third small one next to it.

## Your task

Return **every possible layout** of exactly `boxes` boxes in which no box is more than `depth` levels deep. A box that stands in the outer row is at level 1, a box inside it at level 2, and so on.

- Only the drawing counts. The boxes have no names or sizes.
- Sort the layouts the way Python sorts strings, where `[` comes before `]`.
