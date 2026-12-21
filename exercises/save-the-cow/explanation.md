## Idea

Keep the state of the game in a few attributes: the word, the letters found, the guesses that are left and the status. Every guess updates them in the same order.

## How the code works

1. `guess` raises an error if the game is over.
2. `update_remaining_guesses` stores a correct new letter. A wrong letter, or one that was already found, costs a guess.
3. `update_masked_word` writes the word again, with `_` for every letter that hasn't been found.
4. `update_status` sets the status: won if no letter is hidden, lost if too many guesses were wrong, and ongoing otherwise.

## Why it is correct

The masked word depends only on the word and the letters found, so building it again each time can't get out of step. The check for a win comes before the check for a loss, so finding the last letter always wins. The status changes only inside `guess`, and no guess is possible once the game is over.

## Complexity

- **Time:** O(w · g) for each guess, with a word of w letters and g letters found, because `guesses` is a list. Both are tiny.
- **Space:** O(w).

## Edge cases and easy mistakes

- **Nine wrong guesses are still allowed.** The tenth loses, which is why the check is `< 0`. After that, the counter is set back to 0.
- **Guessing a found letter again** costs a guess.
- **A letter that appears several times** is shown everywhere at once.
- A wrong letter isn't stored, but guessing it again costs another guess, as it should.

## Other approaches

- **A set for the found letters** makes the lookups O(1), and shows that the order doesn't matter.
- **Work out the status when asked**, from the word and the counters, instead of storing it. Then it can never be out of date.
- **`"".join(c if c in found else "_" for c in word)`** replaces the loop that builds the masked word.
