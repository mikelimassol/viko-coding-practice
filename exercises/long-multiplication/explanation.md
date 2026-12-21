## Idea

Multiply as on paper. The digit in place `i` times the digit in place `j` belongs to place `i + j`. Add every product there, keep one digit, and carry the rest to the next place.

## How the code works

1. `worth` gives the value of each digit, and `base` is how many digits there are.
2. `places` has room for all the digits of the result, with the lowest first.
3. For each digit of `first`, go through all the digits of `second`. The old value of the place, the product and the carry are added up.
4. The remainder stays in the place, and the rest is the new carry. The last carry goes into the next free place.
5. Zeros at the front are removed, and the values are turned into digits again.

## Why it is correct

A product of two digits is worth their product times the base to the power of `i + j`, so it is added in the right place. Carrying moves whole bases to the next place without changing the total.

The carry is always smaller than the base. Two numbers with n and m digits have a product with at most n + m digits, so there is enough room.

## Complexity

- **Time:** O(n · m).
- **Space:** O(n + m).

## Edge cases and easy mistakes

- **Zero times anything:** remove zeros only as long as more than one place is left.
- **`places[i + len(second)] = carry`** can set the value instead of adding, because nothing has been written there yet.
- **The first digit on the planet is zero**, whatever it looks like.
- **Capital and small letters** are different, so don't change them.

## Other approaches

- **Add up all the products first** and carry once at the end: shorter, since Python's numbers have no limit.
- **Turn both into Python numbers:** easy, but changing the base of very long numbers takes O(n²) as well, and it avoids the exercise.
- **Karatsuba's method:** splits the numbers into halves and needs three products instead of four. Faster for thousands of digits.
