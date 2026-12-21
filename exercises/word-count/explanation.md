## Idea

A regular expression finds the words, and a `Counter` counts them. The work is in describing exactly what a word is.

## How the code works

1. The text is turned into small letters.
2. The pattern matches letters and digits, and after them optionally an apostrophe with more letters.
3. `finditer` gives every match, and `group(0)` is the whole word.
4. `Counter` adds them up. It is a dictionary, so it can be returned as it is.

## Why it is correct

Everything that isn't part of the pattern separates words: spaces, line breaks, commas and so on. An apostrophe only counts when letters stand on both sides. So `don't` is one word, while the quotes around `'large'` are left out.

## Complexity

- **Time:** O(n) for a text of n characters.
- **Space:** O(w) for w different words, and O(n) for the copy in small letters.

## Edge cases and easy mistakes

- **Quotes around a word** are the same character as an apostrophe. Splitting at everything except letters and `'` leaves `'large'` with its quotes.
- **`split()`** only looks at spaces, and keeps punctuation, as in `car:`.
- **`re.findall` with a group** returns only the group, not the word. That is why `finditer` and `group(0)` are used.
- **Underscores** belong to `\w`, so a pattern with `\w+` would keep them.

## Other approaches

- **A group that isn't captured:** with `(?:'[a-z]+)?`, `findall` returns whole words, and `Counter(re.findall(...))` is enough.
- **Split and strip:** split at everything except letters, digits and apostrophes, then remove quotes with `strip("'")`. Remember to drop empty pieces.
- **A dictionary with `get(word, 0) + 1`** does the same as `Counter`.
