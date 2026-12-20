## Idea

Don't draw the fence. Just work out on which rail each character lies: the rails repeat as 0, 1, 2, …, down and up again. Sorting the positions by rail gives the order in which they are read, and the same order can be turned round for decoding.

## How the code works

1. `fence_pattern` repeats the rails down (`0` to `rails - 1`) and up again (`rails - 2` to `1`), and pairs each with a position in the text.
2. `encode` sorts these `(rail, position)` pairs, and reads the characters in that order.
3. `decode` sorts them in the same way. The first character of the message belongs to the first pair, and so on.
4. Sorting by the original position then puts the characters back in place.

## Why it is correct

The cipher reads rail by rail, and from left to right on each rail. Sorting pairs of rail and position gives exactly that order. Encoding moves the character at `position` to its place in the sorted list, and decoding makes the opposite move with the same list, so the two cancel out.

## Complexity

- **Time:** O(n log n) for the sort, with a message of n characters.
- **Space:** O(n).

## Edge cases and easy mistakes

- **The top and bottom rail** appear once per zigzag, and the others twice. So the way up leaves out both ends. Including them is the usual mistake.
- **More rails than characters:** the message stays as it is.
- **One rail:** the way up is empty, and the message stays the same.
- The sort must use the position as well as the rail, or the order on a rail is left to chance.

## Other approaches

- **One list per rail:** add each character to its rail and join the rails. Encoding is O(n) and easy to read. For decoding, fill the rails with positions instead.
- **A step formula:** on rail `r`, the gaps alternate between two fixed sizes. O(n) without any lists, but easy to get wrong.
- **A two-dimensional grid** wastes space, because most of it is empty.
