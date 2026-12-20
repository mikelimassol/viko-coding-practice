## Idea

Number the letters from 0 to 25. Encoding is the formula `(a * x + b) % 26`. To decode, undo it step by step: subtract `b`, then multiply by the number that cancels out `a`.

## How the code works

1. `mod_inverse` looks for the number that gives 1 when it is multiplied by `a`, modulo 26. If there is none, it returns 1.
2. `translate` goes through the text. Digits stay as they are, letters are changed by the formula, and everything else is dropped.
3. `encode` puts the result into blocks of five.
4. `decode` uses the same function with the other formula. The spaces are dropped as well.

## Why it is correct

Multiplying by `a` and then by its inverse is the same as multiplying by 1. So decoding gives back every letter. An inverse exists only if `a` has no common factor with 26. Otherwise several letters would be encoded as the same one, and couldn't be decoded.

## Complexity

- **Time:** O(n) for a text of n characters. The search for the inverse is limited by 26.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A bad `a`**, such as 2 or 13, must raise a `ValueError`, for encoding as well.
- **A weak point of this solution:** 1 means both "no inverse" and "the inverse is 1". So `a = 1` is refused, although it is valid. Checking `gcd(a, 26) != 1` avoids that.
- **Negative numbers** when decoding are no problem, because `%` gives a positive result in Python.
- **Decoded text has no blocks.**

## Other approaches

- **`pow(a, -1, 26)`** gives the inverse directly, and raises a `ValueError` if there is none. The message has to be changed.
- **A table for all 26 letters** with `str.maketrans`: work out the formula once per letter, and let `translate` do the rest. For decoding, turn the table round, and no inverse is needed at all.
