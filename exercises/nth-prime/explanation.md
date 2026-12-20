## Idea

Go through the numbers in order, and test each one for divisors. It is enough to try the primes that are already known, up to the square root.

## How the code works

1. `prime_candidates` gives 2 and 3, and then only the neighbours of multiples of 6.
2. `is_prime` divides the candidate by the known primes. If one divides it, it isn't a prime.
3. As soon as a known prime is larger than the square root, the candidate is a prime.
4. Primes are collected until there are enough.

## Why it is correct

A number that isn't a prime has a prime divisor that is at most its square root. All of those are already in `known`, because the candidates come in order.

After 3, each prime is next to a multiple of 6: the numbers 6k, 6k + 2 and 6k + 4 are even, and 6k + 3 can be divided by 3. So nothing is skipped by mistake.

## Complexity

- **Time:** about O(m · √m / log m) at most for a result m, and much less for most numbers, because they have a small divisor.
- **Space:** O(n) for the known primes.

## Edge cases and easy mistakes

- **0 and negative numbers** raise a `ValueError`.
- **The first prime is 2**, so the count starts at 1.
- **Squares of primes**, such as 25: the square root itself has to be tested, so the loop stops only at `item > sqrt_candidate`.
- **`math.isqrt`**, or `item * item > candidate`, is safer than `sqrt` for huge numbers.

## Other approaches

- **A sieve with an estimate:** for n of 6 or more, the n-th prime is below `n * (log(n) + log(log(n)))`. One sieve up to there finds it. Much faster for large n.
- **Divide by all numbers** up to the square root: simpler, and fast enough for a few thousand primes.
