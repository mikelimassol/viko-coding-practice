## Idea

Clean first, then check, then split. Once the separators are gone and the number has exactly ten digits, the area code, exchange and subscriber number are at fixed positions.

## How the code works

1. `_clean` removes brackets, spaces, `+`, `-` and dots with a regular expression.
2. Letters or other punctuation that are left raise an error.
3. `_normalize` checks the length, then the country code if there are 11 digits, then the first digit of the area code and of the exchange.
4. Counting positions from the end (`number[-10]`, `number[-7]`) works with and without the country code.
5. The last ten digits are stored, and the parts are slices of them.

## Why it is correct

A valid number has ten digits, or eleven that start with 1. The area code and the exchange start with 2 to 9. Each rule has its own check, and all of them must pass before anything is returned. So the slices always hold three, three and four digits.

## Complexity

- **Time:** O(n) for n characters.
- **Space:** O(n).

## Edge cases and easy mistakes

- **The order of the checks** decides which message is given if several rules are broken.
- **In `[() +-.]`, the part `+-.` is a range** from `+` to `.`, which also includes the comma. To mean a plain hyphen, put it at the end or write `\-`.
- **Eleven digits** are only valid with a 1 in front, and the 1 isn't part of the result.
- The final `return None` is never reached with digits only.

## Other approaches

- **One regular expression** for the whole number, with groups for the three parts. Compact, but it can't say what exactly is wrong.
- **`"".join(filter(str.isdigit, number))`** cleans the number in one step, if the errors for letters and punctuation aren't needed.
