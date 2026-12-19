Every planet has its own way of writing numbers. They all work like ours, with the most valuable digit first. But each planet has **its own digits**, and not always ten of them. The space station needs a calculator for all of them.

## Your task

`digits` lists the digits of a planet, from the lowest to the highest. The first one is worth 0, the second one 1, and so on. If there are 12 digits, the planet counts in twelves: each place is worth 12 times as much as the place on its right.

`first` and `second` are two numbers in this writing. Return their **product**, in the same writing.

- The result has no zeros at the front. If it is zero, it is a single zero digit.
- Capital and small letters are different digits.
- The numbers are long. Try to work with one digit at a time, as you would on paper, instead of turning them into Python numbers.
