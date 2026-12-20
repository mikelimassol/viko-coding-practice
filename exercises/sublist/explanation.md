## Idea

Three of the four answers depend on one question: does one list contain the other as an unbroken run? Write that as a helper function, and ask it in both directions.

## How the code works

1. If the lists are equal, return `EQUAL`.
2. If the first contains the second, it is a `SUPERLIST`. If the second contains the first, it is a `SUBLIST`. Otherwise they are `UNEQUAL`.
3. `contains` says yes at once for an empty second list, and no if it is longer than the first.
4. Otherwise it tries each start position where the second list still fits, and compares the items one by one. The `else` of the inner `for` runs only if no `break` happened, which means that everything matched.

## Why it is correct

A run of `m` items inside a list of `n` can only start at positions 0 to `n - m`, and all of these are tried. Equality is checked first, so when `contains` is true the lists really are different, and the answer is a true superlist or sublist.

## Complexity

- **Time:** O(n · m) in the worst case, such as a long list of equal numbers in which only the last item differs. Usually the first comparison fails and it is close to O(n).
- **Space:** O(1).

## Edge cases and easy mistakes

- **Empty lists:** two are equal, and an empty list is a sublist of every other.
- **Order and gaps matter:** `[1, 3]` is not a sublist of `[1, 2, 3]`, so sets don't work.
- After a partial match, the search must go on from the **next** start, not from where it failed. `[1, 2]` is in `[1, 1, 2]`.
- Turning the lists into strings is tempting, but `[1, 2]` would then be found inside `[11, 2]` unless you add separators on both ends.

## Other approaches

- **Compare slices:** `any(a[i:i + m] == b for i in range(len(a) - m + 1))` does the same in one line, and is faster in practice.
- **KMP search:** works out in advance how far a partial match can be reused, for O(n + m). Worth mentioning in an interview, but rarely worth writing.
