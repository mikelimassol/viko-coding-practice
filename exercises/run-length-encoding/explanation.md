## Idea

For encoding, group equal neighbours and write how many there are. For decoding, find each number with the character after it, and repeat that character.

## How the code works

1. `groupby` gives each run of equal characters. The helper counts it, and leaves the number out if it is 1.
2. The pieces are joined together.
3. For decoding, the pattern `(\d+)(\D)` matches a number followed by one other character. `sub` calls the function for every match, which returns the character repeated that many times.
4. Characters without a number aren't matched, so they stay as they are.

## Why it is correct

`groupby` splits the text into its longest runs of equal neighbours, so encoding is complete and has no two groups of the same character in a row. The text to encode holds no digits, so in the encoded text every digit belongs to a count. Decoding can therefore always tell the two apart, and gives the original back.

## Complexity

- **Time:** O(n) for n characters of input and output together.
- **Space:** O(n).

## Edge cases and easy mistakes

- **Counts of more than one digit**, such as `12W`: reading a single digit isn't enough. `\d+` takes them all.
- **Single characters** have no number, not a 1.
- **Spaces** are characters like any other, and `\D` includes them.
- **An empty text** works in both directions.
- `groupby` only groups **neighbours**, which is right here. A `Counter` would mix separate runs.

## Other approaches

- **A loop with a counter:** compare each character with the one before, and write the group when it changes. The classic interview version. Don't forget the last group.
- **A regular expression for encoding:** `sub(r"(.)\1+", ...)` finds runs of two or more.
