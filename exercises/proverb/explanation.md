## Idea

Each line connects two neighbouring words: for want of the first, the second was lost. So the lines follow from the pairs of neighbours, plus one last line about the first word.

## How the code works

1. Without any items, the result is an empty list.
2. `zip(rhyme_items, rhyme_items[1:])` pairs each item with the one after it.
3. Every pair becomes one line.
4. The last line names the first item, with the qualifier in front of it if there is one.

## Why it is correct

A list of `n` items has `n - 1` pairs of neighbours, and `zip` gives exactly these, because it stops at the end of the shorter list. The last line is added after them, so it is there even for a single item.

## Complexity

- **Time:** O(n) for n items.
- **Space:** O(n) for the lines.

## Edge cases and easy mistakes

- **No items:** without the check, `rhyme_items[0]` raises an `IndexError`.
- **One item:** there are no pairs, only the last line.
- **`qualifier` comes after `*rhyme_items`**, so it must be given by name. It may be `None`.
- The `print` at the top is left over from testing and has no effect on the result. Leave it out of your own code.

## Other approaches

- **`itertools.pairwise(rhyme_items)`** says directly what the `zip` does.
- **Join the qualifier and the item** with `" ".join(filter(None, [qualifier, rhyme_items[0]]))`. Then one line of code covers both endings.
