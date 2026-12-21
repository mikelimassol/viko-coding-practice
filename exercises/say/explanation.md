## Idea

Read a large number in parts: how many billions, how many millions, how many thousands, and the rest. Each part is a smaller number, which the same function can say.

## How the code works

1. `small` has the words up to nineteen, and `tens` those for twenty, thirty and so on.
2. Numbers outside the range raise an error.
3. Below 20, the word is looked up. Below 100, the tens and the ones are joined with a dash.
4. Below 1,000, it is the word for the hundreds, "hundred", and the rest.
5. For each larger unit, the function says the number of units, adds its name, and then says the rest.
6. If the rest is 0, it is left out.

## Why it is correct

Every number is split into a number of units and a rest that is smaller than the unit. Both are smaller than the number itself, so the calls come to an end. The unit that is chosen is the largest one that fits, so the number of units is always below 1,000.

## Complexity

- **Time:** O(1), because the numbers have at most twelve digits.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Zero** is said only when the whole number is 0, and never as a rest.
- **Exactly a trillion** is already too large.
- **No "and"** between hundreds and tens.
- **`1e3` is a decimal number**, so `number // kilo` is one as well. Looking up `3.0` in the dictionary finds the entry for 3, so it works, but `1_000` would be cleaner.

## Other approaches

- **Groups of three digits:** split the number with `divmod(number, 1000)` again and again, say each group, and add "thousand", "million" or "billion". No repeated cases.
- **A list of units:** `[(10**9, "billion"), (10**6, "million"), ...]` with one loop replaces the four similar blocks. The easiest way to improve this code.
