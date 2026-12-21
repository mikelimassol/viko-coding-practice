## Idea

Read the strand three letters at a time, look each group up in a table, and stop at the first stop codon.

## How the code works

1. `CODONS` maps every codon to its protein or to `STOP`.
2. `_chunkstring` is a generator of pieces with three letters.
3. `map(of_codon, ...)` translates them one at a time. An unknown codon raises a `ValueError`.
4. The loop collects the proteins, and ends at `STOP`.

## Why it is correct

Codons don't overlap, and start at positions 0, 3, 6 and so on, which is what the step of 3 gives. Both the generator and `map` work only when the loop asks for the next value. So nothing after a stop codon is ever looked at, and wrong letters there don't matter.

## Complexity

- **Time:** O(n) for a strand of n letters.
- **Space:** O(n) for the proteins. The pieces are made one at a time.

## Edge cases and easy mistakes

- **An incomplete codon at the end** is an error, but only if no stop codon came before it. Checking `len(strand) % 3` at the start would be too strict.
- **Translating everything first**, for example with a list comprehension, raises errors for codons after the stop.
- **An empty strand** gives an empty list.
- **A stop at the start** gives an empty list too.

## Other approaches

- **`itertools.takewhile`** can replace the loop: take proteins as long as they aren't `STOP`.
- **`itertools.batched(strand, 3)`** makes the groups, as tuples that have to be joined.
- **A `match` statement** can list the codons of each protein side by side. A dictionary is easier to change.
