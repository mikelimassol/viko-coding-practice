## Idea

Go through the pattern part by part. For each part, remember which beginnings of the name can be matched so far. So all the possibilities are followed at once, and nothing has to be tried again.

## How the code works

1. The pattern is split into parts: a character with no sign, a `+` or a `?`.
2. `reached[n]` says whether the parts so far can match exactly the first `n` letters. At first, only `n = 0` is true.
3. For each part, a new list is built. If the part may be missing (`?`), everything that was reached stays reached.
4. If the letter fits, the part can match it after a beginning that was reached before.
5. With `+`, it can also follow its own match, which is `following[end - 1]`.
6. The name matches if its whole length is reached at the end.

## Why it is correct

A part ends at a letter in one of three ways: it is skipped, it matches this letter as its first, or it is a `+` that has matched the letter before and goes on. The three conditions are precisely these. So each list is right if the one before it was, and the first one is.

## Complexity

- **Time:** O(p · n) for each name of n letters and a pattern of p parts.
- **Space:** O(n).

## Edge cases and easy mistakes

- **The whole name must match**, so only the last entry counts.
- **`_+`** may match different letters each time, because `_` fits every one.
- **`+` needs at least one** letter. So without a match before, it can't be skipped.
- **An empty beginning** stays reachable only over parts with `?`.

## Other approaches

- **Recursion with `cache`** over the two positions: easier to find, and just as fast.
- **Recursion without storing:** exponential for patterns with many `+` and `?`. The tests contain such patterns.
- **The `re` module** with `_` changed to `.` and `fullmatch`: short, but it works by trying and stepping back, so the same patterns can make it extremely slow.
