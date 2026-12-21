## Idea

The score is a sum of powers of two, so each allergy is one bit of the number. Testing for an allergy means looking at a single bit.

## How the code works

1. The list holds the allergies in the order of their values: 1, 2, 4, 8 and so on. The position in the list is the number of the bit.
2. `allergic_to` builds a number with only this bit set (`1 << position`) and combines it with the score using `&`.
3. `bool` turns the result into `True` or `False`.
4. `lst` collects every allergy for which the test is true.

## Why it is correct

Every whole number can be written as a sum of different powers of two in exactly one way. So the bits of the score say exactly which values were added. `&` keeps only the bit that was asked for, and the result is 0 if it isn't set.

## Complexity

- **Time:** O(1), because there are always eight allergies.
- **Space:** O(1).

## Edge cases and easy mistakes

- **Scores above 255** contain allergens that aren't listed. Only the lowest eight bits are looked at, so the rest is ignored.
- **`<<` binds more tightly than `&`**, so no brackets are needed here. `==`, however, binds less tightly than `&` in Python, unlike in C.
- **The order of `lst`** follows the list, not the size of the values in the score.
- **A score of 0** means no allergies.

## Other approaches

- **A dictionary from name to value**, as in the task, and `score & VALUES[item]`. Nothing depends on the order of a list.
- **`enum.Flag`** is made for this in real code: the members are combined with `|` and tested with `in`.
- **Subtract the largest value that fits** again and again. It works for scores up to 255, but larger ones need care.
