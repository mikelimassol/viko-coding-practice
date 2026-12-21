## Idea

Cut the number into groups of 7 bits. The eighth bit of every byte says whether more bytes follow. So small numbers need one byte, and large ones take as many as they need.

## How the code works

1. `encode_single` takes the lowest 7 bits with `& 0x7f` first. This is the last byte, so its top bit stays 0.
2. While something is left, it takes the next 7 bits and sets the top bit with `| 0x80`.
3. The bytes were collected from the back, so the list is turned round.
4. `decode` moves the number 7 bits to the left for each byte, and adds the lower 7 bits.
5. A byte without the top bit ends the number. If the last byte of all has it set, the sequence is incomplete.

## Why it is correct

Encoding writes the number in base 128, and decoding reads it from the highest digit to the lowest with `number * 128 + digit`. The top bit marks every byte except the last one of a number, so the decoder always knows where one number ends and the next begins.

## Complexity

- **Time:** O(b) for b bytes. Joining the lists with `sum` copies them again and again, which makes `encode` O(b²) for very many numbers.
- **Space:** O(b).

## Edge cases and easy mistakes

- **0** still needs one byte. Taking the first group before the loop handles this. A plain `while number` loop would return nothing.
- **The order of the operators:** `number & 0x7f | 0x80` works, because `&` binds more tightly than `|`.
- **An incomplete sequence** must raise an error, even if complete numbers come before it.
- **The bit belongs to all bytes but the last.** Setting it the other way round is a common mix-up.

## Other approaches

- **`divmod(number, 128)`** does the same without bit operations, and shows that it is base 128.
- **`itertools.chain.from_iterable`**, or `extend` in a loop, joins the lists in O(b).
- **Check once at the end:** if the last byte has the top bit set, raise the error after the loop. Simpler than comparing the index every time.
