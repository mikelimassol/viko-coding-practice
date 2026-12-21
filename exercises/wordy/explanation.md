## Idea

Remove the question around the sum, then read it from left to right: a number, then again and again an operation and a number. There is no precedence, so the result so far can be updated at each step.

## How the code works

1. The slice `question[8:-1]` removes `What is ` and the question mark. If nothing is left, or the question starts differently, an error is raised.
2. The words are reversed, so that `pop()` takes the next one quickly.
3. The first word must be a number.
4. The inner loop collects words until a number comes. `divided by` consists of two words, so they are joined.
5. The operation is looked up in `VALID_OPERATIONS` and applied.
6. The `else` of the inner loop runs if no number came. It decides between an unknown operation and a syntax error.

## Why it is correct

Reading from left to right and updating `main_value` is exactly how the task defines the order: `3 plus 2 multiplied by 3` is 15. Each round uses up one operation and one number, so every valid question is read completely, and anything else ends in one of the errors.

## Complexity

- **Time:** O(n) for n words.
- **Space:** O(n).

## Edge cases and easy mistakes

- **Only a number**, as in `What is 5?`, is a valid question.
- **Negative numbers** are handled by `int`.
- **Two kinds of error:** an operation that nobody knows (`cubed`), and known words in the wrong order (`1 plus plus 2`).
- **`floordiv`** rounds down, so a division that doesn't come out even with a negative number gives a lower result than cutting off.
- Never use `eval` on text from outside.

## Other approaches

- **Replace first:** turn `multiplied by` and `divided by` into single words, then split. Numbers and operations then take turns, and the code becomes a simple loop over pairs. This is the cleaner solution.
- **A regular expression** for each step: `(-?\d+)` and the list of operations. It finds errors at the exact place.
