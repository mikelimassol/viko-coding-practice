## Idea

An acronym is the first letter of every word. The only hard part is deciding where a word starts, and a regular expression can describe that in one line.

## How the code works

1. The pattern has two parts. `[A-Z]+['a-z]*` matches a word that starts with one or more capitals, and `['a-z]+` matches a word in small letters.
2. `re.findall` returns all the words in the phrase. Everything else, such as spaces, hyphens and underscores, separates words and is skipped.
3. The first character of each word is turned into a capital, and they are joined together.

## Why it is correct

`findall` goes from left to right and always takes the longest run that fits the pattern. So `PNG` is one word and not three, and `HyperText` is split into `Hyper` and `Text`, because a new capital can't continue a word in small letters. The apostrophe belongs to a word, so `Halley's` isn't split.

## Complexity

- **Time:** O(n) for a phrase of n characters.
- **Space:** O(n) for the list of words.

## Edge cases and easy mistakes

- **Hyphens** separate words: `Liquid-crystal display` gives `LCD`.
- **Apostrophes** don't. Splitting at everything that isn't a letter would add an `S` for `Halley's`.
- **Words in capitals** give one letter only.
- **Underscores** around a word, as in `_Not_`, must be ignored. Splitting only at spaces and hyphens leaves the underscore as the first character.

## Other approaches

- **Replace and split:** turn `-` and `_` into spaces, call `split()` and take the first letter of each word. No regular expression is needed, and it is easy to read. It doesn't split `HyperText`, which the tests may or may not ask for.
- **One loop with a flag** for "the next letter starts a word". The most explicit version, and the longest.
