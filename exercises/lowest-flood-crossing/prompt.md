A river has burst its banks, and a rescue truck has to get through the flooded land. The shallower the water, the safer it is.

## Your task

`depths` is a map of the flooded land with one list per row, and each number is the depth of the water in that square. The truck can start from **any square in the first column** and has to get to **any square in the last one**. It goes from square to square: up, down, left or right.

A crossing is as dangerous as the **deepest square** on it, the first and the last one included. Return `[depth, squares]`:

- `depth` is the deepest water that the truck has to get through on the **safest crossing**;
- `squares` is the number of squares on the **shortest** crossing with no water deeper than that. The first and the last square count too.
