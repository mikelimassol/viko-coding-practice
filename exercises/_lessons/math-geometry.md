## When to use it

When the work is arithmetic or moving around a grid, and the trick is a known fact rather than a data structure: crossing out multiples to find primes, or walking a matrix layer by layer. Careful bookkeeping matters more than cleverness.

## How to spot it

- Primes, divisors, digits, number bases.
- Rotating, transposing or walking around a matrix.
- Limits where testing each number on its own would be too slow.

## Template

```python
def primes_up_to(limit):
    is_prime = [True] * (limit + 1)
    is_prime[:2] = [False] * min(2, limit + 1)
    for number in range(2, int(limit ** 0.5) + 1):
        if is_prime[number]:
            for multiple in range(number * number, limit + 1, number):
                is_prime[multiple] = False
    return [n for n, prime in enumerate(is_prime) if prime]

def spiral(size):
    grid = [[0] * size for _ in range(size)]
    row = col = 0
    d_row, d_col = 0, 1
    for value in range(1, size * size + 1):
        grid[row][col] = value
        r, c = row + d_row, col + d_col
        if not (0 <= r < size and 0 <= c < size) or grid[r][c]:
            d_row, d_col = d_col, -d_row  # turn right
        row, col = row + d_row, col + d_col
    return grid
```

## Common mistakes

- Off-by-one limits: `range(stop)` leaves out `stop`.
- Floating-point maths where whole numbers are needed; use `//` and `math.isqrt`.
- Small inputs: 0, 1, an empty grid, a 1 × 1 grid.
- Building a grid with `[[0] * n] * n`, which repeats one row.
