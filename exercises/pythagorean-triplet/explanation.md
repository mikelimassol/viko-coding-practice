## Idea

Instead of trying numbers, generate the triplets directly with Euclid's formula. For whole numbers `m > n`, the values `m² - n²`, `2mn` and `m² + n²` always form a Pythagorean triplet. Every triplet is a multiple of a "primitive" one, whose three numbers have no common factor.

## How the code works

1. `euclidian_coprimes(limit)` finds pairs `(m, n)` with `m * n == limit // 2`, where one is odd and the other even, and they share no factor.
2. `primitive_triplets` puts each pair into the formula, and swaps the first two values if needed so that `a < b`.
3. `triplets_in_range` goes through every possible value of `2mn` (always a multiple of 4), and yields each primitive triplet and its multiples while the largest side is within the range.
4. `triplets_with_sum` keeps the triplets whose sum is right. The longest side is always less than half the sum, so the range ends at `number // 2`.

## Why it is correct

Euclid's formula gives every primitive triplet exactly once when `m` and `n` are coprime and not both odd. Every other triplet is a multiple of exactly one primitive one. So the generator produces each triplet once, and the filter on the sum keeps the right ones.

The longest side `c` is less than `a + b`, because the sides form a triangle, so `c` is less than half the sum.

## Complexity

- **Time:** at most O(n√n) for a sum of n, because each of the n/8 values of `2mn` needs a search for divisors up to its square root.
- **Space:** O(1) besides the result, because the triplets are generated one at a time.

## Edge cases and easy mistakes

- A sum may have several triplets, or none, in which case the result is an empty list.
- Forgetting the multiples misses triplets such as `[6, 8, 10]`, which the formula with coprime numbers doesn't give.
- Each triplet must be in ascending order, hence the swap.

## Other approaches

- **Solve for `b`:** with `a + b + c = n` and `a² + b² = c²`, you get `b = n(n - 2a) / (2(n - a))`. Try each `a`, and keep it if `b` is a whole number greater than `a`. This is O(n), much shorter, and the version to write in an interview.
- **Two pointers:** fix `c`, then move `a` up and `b` down until the sum fits. This is O(n²).
- **Three nested loops:** O(n³), far too slow for large sums.
