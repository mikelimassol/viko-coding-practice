## Idea

Without machine `i`, the result is the product of everything before it times the product of everything after it. Two passes give both: one from the front, one from the back.

## How the code works

1. In the first pass, `product` holds the parts that come out before each machine, starting with `start`. It is stored before the machine's own factor is multiplied in.
2. In the second pass, `product` holds the factors after each machine, starting with 1. It is multiplied into the stored value.
3. Every product is cut to four digits with `% 10_000`.

## Why it is correct

After the first pass, `shown[i]` is `start` times all the factors before `i`. The second pass multiplies it by all the factors after `i`. Only the factor `i` itself is left out.

Cutting to four digits along the way is allowed, because the last four digits of a product depend only on the last four digits of its factors.

## Complexity

- **Time:** O(n), two passes.
- **Space:** O(n) for the result, and O(1) besides.

## Edge cases and easy mistakes

- **Dividing the whole product by each factor fails twice:** a factor of 0 can't be divided out, and after cutting to four digits, division no longer gives the right answer.
- **One broken machine:** only its own entry can be different from 0. **Two broken machines:** every entry is 0.
- **A single machine:** the result is `start`, cut to four digits.
- Without cutting in between, Python still gives the right answer, but the numbers grow huge and slow.

## Other approaches

- **Two lists**, one with the products before and one with those after, are easier to read, and use O(n) more space.
- **Count the zeros and divide** works for exact products without a counter, but has several special cases.
- **Multiply all the others for every machine:** O(n²).
