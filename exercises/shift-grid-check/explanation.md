## Idea

All three rules are the same rule: nobody may appear twice in one place. Give each ward, hour and zone a key, and remember every pair of name and place. A pair that is seen again breaks a rule.

## How the code works

1. Go through all the squares and skip the empty ones.
2. The zone of a square is `(ward // height, hour // width)`.
3. For each of the three places, check whether the name was seen there. If so, add it to `clashes`.
4. Store the pair.
5. Return the names in alphabetical order.

## Why it is correct

Whole-number division gives the same result for all squares of one zone, and a different one for other zones. So each square belongs to exactly one ward, one hour and one zone. A rule is broken exactly when the same name gets the same place twice, and the second time is noticed.

## Complexity

- **Time:** O(s) for s squares, plus sorting the names of those who break a rule.
- **Space:** O(s), with three entries for each square.

## Edge cases and easy mistakes

- **The words `"ward"` and `"hour"` in the key** keep the two apart. Otherwise ward 2 and hour 2 would be mixed up.
- **Empty shifts** are skipped, or the empty name would break every rule.
- **A name that breaks several rules** is listed once, because `clashes` is a set.
- **The grid may not be square**, so `height` and `width` must not be swapped: `height` counts wards.

## Other approaches

- **Three lists of sets**, one for each kind of place: the same work, and perhaps clearer. You need to know how many zones there are.
- **Three separate passes** over the rows, columns and zones: easier to write one at a time, but with three times as many loops.
