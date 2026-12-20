## Idea

Move each letter forward by `key` places in the alphabet, and start again at `a` after `z`. Capital letters use their own alphabet, and everything else stays.

## How the code works

1. For each character, check whether it is a small or a capital letter.
2. `index` gives its place in the alphabet. The key is added, and `% 26` goes back to the start when needed.
3. The new letter is added to the result. Other characters are added unchanged.

## Why it is correct

The places go from 0 to 25. The remainder after a division by 26 brings every sum back into this range, and moves by exactly `key` places around the circle. Each alphabet is handled on its own, so capitals stay capitals.

## Complexity

- **Time:** O(n) for a text of n characters, because the alphabet has a fixed size.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A key of 0 or 26** changes nothing.
- **Larger and negative keys** work because of `%`.
- **Spaces, digits and punctuation** stay as they are.
- **`char.isalpha()`** would also accept letters like `é`, which aren't in the alphabet.
- **Adding to a string in a loop** can be slow for long texts. `join` is the safe way.

## Other approaches

- **`str.maketrans`:** build the table from the alphabet and its moved version, `a[key:] + a[:key]`, and let `translate` do the work. The shortest and fastest version. Take the remainder of the key first.
- **`ord` and `chr`:** `chr((ord(char) - 97 + key) % 26 + 97)`. No search in the alphabet, but two numbers to remember for capitals and small letters.
