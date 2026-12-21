## Idea

Divide by 2 as often as possible, then by 3, and so on. Every divisor that is found this way is a prime.

## How the code works

1. `divisor` starts at 2.
2. As long as it divides the number, it is added to the list, and the number is divided by it.
3. Then the next divisor is tried.
4. When the number is 1, everything has been found.

## Why it is correct

When a divisor is tried, all the smaller ones have been divided out completely. So if it fits, it can't have a smaller factor itself, because that one would still be in the number. It is therefore a prime. The product of the list and the rest is always the original number, so at the end the list is complete, and it is sorted.

## Complexity

- **Time:** O(p) for the largest prime factor p. For a large prime, that is O(n).
- **Space:** O(log n) for the list.

## Edge cases and easy mistakes

- **1** has no prime factors.
- **The same factor several times** needs `while`, not `if`.
- **A weak point of this solution:** `value /= divisor` makes a decimal number, which is exact only up to about 9 · 10^15. For 3 to the power of 40, the loop never finds the factors. With `//=`, it is always exact.

## Other approaches

- **Stop at the square root:** as soon as `divisor * divisor > value`, the rest is a prime itself and is added. O(√n), and a small change with a great effect. Use this one.
- **Try 2, and then only odd numbers:** half the work.
- **Prepare a sieve**, if many numbers have to be taken apart: store the smallest prime factor of each number.
