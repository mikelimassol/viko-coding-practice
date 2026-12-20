## Idea

Walk along both strands together, and count the positions where the letters differ.

## How the code works

1. Strands of different lengths raise a `ValueError`, because they can't be compared.
2. `zip` gives the pairs of letters at the same position.
3. `a_part != b_part` is `True` or `False`. Python counts these as 1 and 0, so `sum` gives the number of differences.

## Why it is correct

Every position is looked at once, and adds 1 exactly when the letters differ. That is the definition of the Hamming distance. The length check comes first, so `zip` never leaves anything out.

## Complexity

- **Time:** O(n) for strands of length n.
- **Space:** O(1). The generator makes one value at a time.

## Edge cases and easy mistakes

- **`zip` stops at the shorter strand** without a word. Without the length check, `"AB"` and `"ABC"` would have a distance of 0.
- **Two empty strands** have a distance of 0, and aren't an error.
- The message of the error has to match the one in the task.

## Other approaches

- **`zip(a, b, strict=True)`** raises an error by itself when the lengths differ, but with its own message.
- **A loop over the positions** does the same with more code.
- For whole numbers instead of strands, `(a ^ b).bit_count()` gives the number of bits that differ.
