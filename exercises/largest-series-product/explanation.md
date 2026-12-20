## Idea

Cut the digits into every series of the given length, multiply each one, and take the largest product. The input is checked first, so that bad input gives a clear error.

## How the code works

1. `largest_product` handles a size of 0 separately: the product of no numbers is 1.
2. `slices` checks the input: the size may not be larger than the number of digits, may not be negative, and every character must be a digit.
3. It turns the characters into numbers and returns every slice of `size` neighbours. There are `len(numbers) - size + 1` of them.
4. `reduce(mul, slice)` multiplies the digits of one slice, and `max` picks the largest product.

## Why it is correct

Every series of neighbouring digits starts at one of the positions from 0 to `n - size`, and the list comprehension builds the slice for each of them. Taking the maximum over all candidates can't miss the best one.

## Complexity

- **Time:** O(n · k) for n digits and series of length k, because each slice is copied and multiplied.
- **Space:** O(n · k), because `slices` returns a list that holds all of them.

## Edge cases and easy mistakes

- The **order of the checks** decides which error is raised, so keep the order that the tests expect.
- `range(len - size)` without the `+ 1` misses the last series.
- A **0 among the digits** makes the product of every series that contains it 0.
- `str.isdigit` is also true for some other characters, such as `"²"`, which `int` rejects. That doesn't matter for these tests, but is worth knowing.

## Other approaches

- **Sliding window:** keep the product, divide by the digit that leaves and multiply by the one that enters. This is O(n), but a zero can't be divided out. Restart the window after each zero, or count the zeros.
- **`math.prod`** replaces `reduce(mul, ...)` and reads better. It also returns 1 for an empty series.
- A **generator** instead of the list keeps only one slice in memory at a time.
