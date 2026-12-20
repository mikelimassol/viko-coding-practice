## Idea

Write down all the numbers, and cross out the multiples of each prime. What is left are the primes.

## How the code works

1. `prime` has one entry per number from 0 to the limit. 0 and 1 aren't primes.
2. Go through the numbers up to the square root of the limit.
3. If a number isn't crossed out, it is a prime. Cross out its multiples, starting at its square.
4. At the end, list the numbers that are left.

## Why it is correct

A number that isn't a prime has a prime divisor up to its square root, so it gets crossed out by that one. A prime is a multiple of no smaller prime, so it stays.

Starting at the square is enough: a smaller multiple, such as `3 * 5` for 5, has a smaller factor and was crossed out before.

## Complexity

- **Time:** O(n log log n), which is nearly linear.
- **Space:** O(n).

## Edge cases and easy mistakes

- **A limit of 1** gives an empty list.
- **The limit itself** may be a prime, so the list has `limit + 1` entries.
- **The square root has to be included**, or 4, 9 and 25 stay when they are the limit.
- **A limit of 0** fails here, because `prime[1]` doesn't exist.
- **Testing each number with `%`** isn't the sieve. Counting in steps needs no division.

## Other approaches

- **Slices:** `prime[i * i :: i] = [False] * len(range(i * i, n + 1, i))` crosses out everything in one step, much faster. With a `bytearray`, it also needs far less memory.
- **Only odd numbers:** half the memory and half the work.
- **A set of crossed-out numbers:** easy to read, but slower and larger.
- **In sections:** for huge limits, handle one range at a time, using the primes up to the square root.
