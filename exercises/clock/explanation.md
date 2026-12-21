## Idea

Bring every time into the normal form right away: minutes from 0 to 59 and hours from 0 to 23. Then comparing and showing are simple. The operators `//` and `%` do this, for negative numbers too.

## How the code works

1. The constructor stores the values and calls `cleanup`.
2. `cleanup` adds the full hours from the minutes to the hour, then limits hours to 24 and minutes to 60.
3. `__str__` shows both with two digits.
4. `__eq__` compares the text of both clocks.
5. `__add__` and `__sub__` change the minutes and clean up again.

## Why it is correct

`minute // 60` and `minute % 60` always fit together, so the total number of minutes doesn't change. In Python, `//` rounds down and `%` is never negative here: `-40 // 60` is `-1` and `-40 % 60` is `20`, which is 20 minutes in the hour before. After that, each time of day has only one form, so equal times look the same.

## Complexity

- **Time:** O(1) for everything.
- **Space:** O(1).

## Edge cases and easy mistakes

- **The hours must be raised before** the minutes are limited, or the full hours are lost.
- **Negative hours and minutes**, and values over several days, work without special cases.
- **A weak point of this solution:** `clock + 5` changes the clock itself and returns it. After `b = a + 5`, `a` has changed as well. An operator should return a new clock: `return Clock(self.hour, self.minute + minutes)`.
- **`__eq__` without `__hash__`** means that a clock can't be put into a set.

## Other approaches

- **Store only the minutes since midnight:** `(hour * 60 + minute) % 1440`. One number makes comparing and adding trivial, and the hour is worked out when it is shown. The neatest version.
- **A frozen dataclass** gives `__eq__` and `__hash__` for free, and prevents changes.
