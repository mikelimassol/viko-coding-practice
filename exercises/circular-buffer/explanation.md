## Idea

A fixed block of memory is used in a circle. One position says where to write next, another where to read next. When a position reaches the end of the block, it goes on at the start, so nothing ever has to be moved.

## How the code works

1. The buffer is a `bytearray`, in which 0 means "empty".
2. `write` refuses when every place is taken. Otherwise it stores the character and moves `write_point` on.
3. `read` refuses when every place is empty. Otherwise it returns the character at `read_point`, sets the place to 0 and moves on.
4. `overwrite` stores the new character. If the buffer was full, it has just replaced the oldest one, so `read_point` moves on too.
5. `% len(self.buffer)` turns the position after the last into 0.

## Why it is correct

Reading follows writing around the circle, and both go in the same direction. So characters are read in the order in which they were written. In a full buffer, both positions are at the oldest character. Overwriting it makes the next one the oldest, and that is where `read_point` goes.

## Complexity

- **Time:** O(c) for `read` and `write` with a capacity of c, because `all` and `any` look through the buffer. With a counter it would be O(1).
- **Space:** O(c).

## Edge cases and easy mistakes

- **Full or empty?** In both cases the two positions are the same. Something else has to tell them apart: here the zeros, more often a counter.
- **`overwrite` on a buffer with free places** works like `write`, and must not move `read_point`.
- **Two weak points of this solution:** the character with code 0 can't be stored, and `clear` doesn't reset the two positions. If a buffer is cleared while it is only partly full, the next read can return an empty place. In your own version, set both positions to 0 in `clear`.

## Other approaches

- **A list, a start position and a counter:** write at `(start + count) % capacity`. Full and empty are then simple comparisons, every method is O(1), and any value can be stored. This is the version to learn.
- **`collections.deque(maxlen=capacity)`** does all this by itself, and drops the oldest item when it is full. The best choice in real code.
- **A list with `pop(0)`** is simple, but moves everything at each read.
