## Idea

Take the last binary digit off the signal and put it at the end of a new number. The digit taken first ends up at the front, so the order is reversed.

## How the code works

1. `turned` starts at 0.
2. `turned << 1` makes room for one more digit at the end. `signal & 1` is the last digit of the signal, and `|` puts it there.
3. `signal >>= 1` removes the digit from the signal.
4. This is repeated once for every lamp.

## Why it is correct

After `k` rounds, `turned` holds the last `k` digits of the signal in reverse order. After as many rounds as there are lamps, all the digits have moved. Zeros at the front count as lamps, and the fixed number of rounds moves them too.

## Complexity

- **Time:** O(s · l) for s signals and l lamps.
- **Space:** O(1) besides the result.

## Edge cases and easy mistakes

- **Stopping when the signal is 0** loses the zeros at the front. With 4 lamps, 1 must become 8, not 1.
- **The order of the operators:** Python reads `turned << 1 | signal & 1` as `(turned << 1) | (signal & 1)`. Brackets would make it easier to read.
- The last lamp on its own doesn't decide anything: an even signal simply gives a result without the first digit.

## Other approaches

- **As text:** `int(f"{signal:0{lamps}b}"[::-1], 2)`. Short and clear, and the width `0{lamps}` takes care of the zeros.
- **A table for small pieces:** reverse 8 digits at a time with a prepared list. Faster for very many signals.
- **Remember the results** in a dictionary, if the same signals come again and again.
