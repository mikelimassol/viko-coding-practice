## Idea

Every mirror text has a middle. Start at each possible middle and grow to both sides as long as the letters are mirror images of each other. The middle may be a letter, or the gap between two letters.

## How the code works

1. `MIRROR` gives for each letter what it looks like in the mirror. Letters that don't work aren't in it.
2. For each position, two middles are tried: the letter itself, and the gap before it.
3. While both ends are inside the text and fit, the piece grows by one on each side.
4. The loop ends one step too far, so the piece lies between `left` and `right`.
5. Only a longer piece replaces the best one.

## Why it is correct

If a piece is a mirror text, it still is one without its two end letters. So each one can be reached from its middle step by step, and growing stops exactly at the longest for this middle. All middles are tried, from left to right. Of two pieces with the same length, the one with the earlier middle also starts earlier, so the first one stays.

## Complexity

- **Time:** O(n²) in the worst case, such as a text of only `o`.
- **Space:** O(1) besides the result.

## Edge cases and easy mistakes

- **The middle letter must be its own mirror image.** With `left == right`, the test checks just that, so a single `b` is no mirror text.
- **`b` and `d`** fit each other, but not themselves. So this isn't a normal palindrome.
- **Letters without a mirror image:** `get` returns `None`, which never equals a letter.
- **Nothing found:** the result stays an empty string.

## Other approaches

- **A table for all starts and ends:** a piece fits if its ends fit and the inside does. O(n²) time and space.
- **Manacher's algorithm:** O(n), by reusing what is known from earlier middles. Hard to remember, and rarely asked for.
- **Test all pieces:** O(n³).
