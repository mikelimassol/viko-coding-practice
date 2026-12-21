## Idea

Add up all the divisors of the number, apart from itself, and compare the sum with it. Divisors come in pairs, so it is enough to search up to the square root.

## How the code works

1. `divisor_generator` tries all numbers from 2 up to the square root. For every divisor, it also gives the partner, `number // index`.
2. If both are equal, it is given only once.
3. `classify` refuses numbers below 1.
4. It adds 1 for the divisor 1, but not for the number 1 itself.
5. The sum is compared with the number.

## Why it is correct

If `d` divides the number, so does `number / d`, and one of the two is at most the square root. So the search finds every pair. The number itself is the partner of 1, and 1 isn't in the search, so it isn't counted by mistake.

## Complexity

- **Time:** O(√n).
- **Space:** O(1), because the divisors are added up one by one.

## Edge cases and easy mistakes

- **1** has no divisors apart from itself. Its sum is 0, so it is deficient.
- **Square numbers:** without the check, 4 would count the 2 twice.
- **Primes** have the sum 1, so they are deficient.
- **0 and negative numbers** raise a `ValueError`.
- **`math.isqrt`** is exact, while `sqrt` can be wrong for very large numbers.

## Other approaches

- **Try all the numbers up to n / 2:** one line with `sum`, and O(n). Too slow for the large numbers in the tests.
- **From the prime factors:** the sum of all divisors is a product with one factor per prime. Faster if the number has small prime factors.
- **A sieve of sums**, if many numbers have to be classified: add each number to all its multiples.
