## Idea

The last number of the message has either one digit or two. So the number of ways up to a digit is the number up to the digit before, plus the number up to the one before that, if the last two digits form a valid number.

## How the code works

1. `ways` is the number of ways for the message so far, and `before` the number without its last digit. An empty message has one way.
2. Each digit can stand alone, because every digit from 0 to 9 is a letter.
3. The last two digits count only if they are between 10 and 25.
4. Then both values move on by one digit.

## Why it is correct

Every way to read the message ends either with a one-digit number or with a two-digit one, and never with both. So the two groups don't overlap, and together they contain all ways. Their sizes are `ways` and `before`, which are known from the steps before.

## Complexity

- **Time:** O(n).
- **Space:** O(1), not counting that the number itself can get very long.

## Edge cases and easy mistakes

- **A 0 can stand alone** here. In the usual version of this task it can't, so a remembered solution gives wrong results.
- **`05` isn't a number:** the lower limit of 10 takes care of that.
- **25 is the highest**, not 26, because the letters start at 0.
- **Comparing texts** works only because both have two characters. For the first digit, `previous` is empty. A single character like `"2"` is also between `"10"` and `"25"`, but `before` is 0 then.

## Other approaches

- **A list of ways for each length:** the same steps, and easier to follow when you explain it.
- **Recursion with `cache`:** "ways from position i on". Natural, but limited for long messages.
- **Recursion without storing:** exponential, because the same rests are counted again and again.
