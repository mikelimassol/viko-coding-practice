## Idea

One day is the rule "times `factor`, plus `added`". Two such days together are again a rule of the same kind. So you can work out the rules for 1, 2, 4, 8 and more days by doubling, and use only those that add up to `days`.

## How the code works

1. `factor` and `added` describe a block of days. At first, that is one day.
2. If the number of days left is odd, the block is used once on `number`.
3. Then the block is doubled. Doing it twice gives `(x * f + a) * f + a`, so the new factor is `f * f`, and the new `added` is `a * f + a`.
4. `days` is halved, until nothing is left.

## Why it is correct

Every number is a sum of different powers of two: its binary digits. The loop reads these digits from the last to the first, and uses the blocks whose digit is 1. The order of the blocks makes no difference, because they all consist of the same daily rule.

Taking the remainder after each step changes nothing in the result, but keeps the numbers small.

## Complexity

- **Time:** O(log d) for d days.
- **Space:** O(1).

## Edge cases and easy mistakes

- **`added` has to be changed before `factor`**, because its formula needs the old factor.
- **0 days:** the loop doesn't run, but the first line has already taken the remainder.
- **A modulus of 1** gives 0.
- **Without the remainder** on the way, the numbers get millions of digits long.

## Other approaches

- **A matrix:** the rule as a 2 by 2 matrix, raised to a power by the same doubling. Works for more complicated rules too.
- **The formula for a geometric series** needs a division by `factor - 1`, which isn't always possible with remainders.
- **`pow(factor, days, modulus)`** does this for multiplying only. With `added`, it isn't enough.
- **Day by day:** O(d), far too slow here.
