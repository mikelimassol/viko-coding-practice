## Idea

At each house there are two options: skip it and keep the best total so far, or visit it and add it to the best total up to the house before the last one. Only these two totals have to be remembered.

## How the code works

1. In `best_in_row`, `best` is the best total so far, and `before` the one without the last house.
2. For each house, the new best is the larger of "skip" and "visit". Both variables move on by one house.
3. In a circle, the first and the last house are neighbours. So solve two rows, one without the first house and one without the last, and take the better result.

## Why it is correct

If a house is visited, the one before it can't be, so the best total that can be added is `before`. If it isn't, `best` stays. There is no other option.

In a circle, at least one of the two end houses isn't visited. Each of the two rows covers one of these cases, and every plan in them is allowed in the circle.

## Complexity

- **Time:** O(n).
- **Space:** O(1) for the calculation, plus O(n) for the two slices in a circle.

## Edge cases and easy mistakes

- **A single house in a circle** has no neighbours. Without the check `len(amounts) > 1`, both rows would be empty, and the result would be 0.
- **No houses:** the result is 0.
- **Taking every second house** isn't always best, for example with 5, 1, 1, 5.
- **Both variables change at once**, using the old values. In two separate lines, `before` would be lost.

## Other approaches

- **A list with the best total for each house:** the same steps, and easier to check by hand. O(n) space.
- **Recursion with `cache`:** "best from house i on". Easy to write, with a limited depth.
- **Pass borders instead of slices** to avoid the copies.
